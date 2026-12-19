"""Tests for anonymized fleet reliability stats, incremental caching, and /stats TTL cache."""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime, timedelta, timezone

from app.config import settings
from app.models.machine import Machine
from app.models.machine_daily_stats import MachineDailyStats
from app.models.machine_piece import MachinePiece
from app.models.machine_stats_cache import MachineStatsCache
from app.models.user import User
from app.routers import public_stats
from app.services import analytics, fleet_reliability
from tests.conftest import _auth_headers, _login_user, _register_user


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _admin_headers(client, db) -> tuple[dict[str, str], User]:
    _register_user(client, "rel-admin@test.com", "Password123!", "Rel Admin")
    _login_user(client, "rel-admin@test.com", "Password123!")
    user = db.query(User).filter(User.email == "rel-admin@test.com").first()
    user.role = "admin"
    db.commit()
    _login_user(client, "rel-admin@test.com", "Password123!")
    return _auth_headers(client), user


def _mint(client, headers, scopes, machine_ids=None) -> str:
    payload = {"name": f"key-{'-'.join(scopes)}-{uuid.uuid4().hex[:6]}", "scopes": scopes}
    if machine_ids is not None:
        payload["machine_ids"] = machine_ids
    r = client.post("/api/auth/api-keys", json=payload, headers=headers)
    assert r.status_code == 200, r.text
    return r.json()["raw_token"]


def _make_machine(db, owner_id, name: str) -> Machine:
    m = Machine(
        id=uuid.uuid4(),
        owner_id=owner_id,
        name=name,
        token_hash=f"hash-{uuid.uuid4().hex}",
        token_prefix=uuid.uuid4().hex[:8],
    )
    db.add(m)
    db.flush()
    return m


def _add_piece_run(db, machine_id, start_dt: datetime, count: int, step_s: float = 30.0, local_start: int = 1):
    """Insert ``count`` evenly-spaced pieces starting at ``start_dt``."""
    for i in range(count):
        ts = start_dt + timedelta(seconds=i * step_s)
        db.add(
            MachinePiece(
                machine_id=machine_id,
                piece_uuid=uuid.uuid4().hex,
                local_id=local_start + i,
                seen_at=ts,
                created_at=ts,
                classification_status="classified",
                part_id="3001",
                color_id="5",
            )
        )


def test_reliability_uncomputed_before_first_pass(client, db, monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_STATS_API_KEY", "test-key")
    r = client.get("/api/public/fleet/reliability", headers={"X-Stats-Key": "test-key"})
    assert r.status_code == 200
    body = r.json()
    assert body["computed_at"] is None
    assert body["daily_runtime"]["machine_days"] == 0
    assert body["continuous_runs"]["total_runs"] == 0

    r2 = client.get("/api/public/stats", headers={"X-Stats-Key": "test-key"})
    assert r2.status_code == 200
    assert r2.json()["reliability"]["computed_at"] is None


def test_reliability_scope_and_auth(client, db, monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_STATS_API_KEY", "")
    headers, _user = _admin_headers(client, db)
    stats_tok = _mint(client, headers, ["stats:read"])
    fleet_tok = _mint(client, headers, ["fleet:read"])

    assert client.get("/api/public/fleet/reliability", headers=_bearer(stats_tok)).status_code == 200
    assert client.get("/api/public/fleet/reliability", headers=_bearer(fleet_tok)).status_code == 403

    m = client.post("/api/machines", json={"name": "Scoped", "description": "d"}, headers=headers)
    scoped_tok = _mint(client, headers, ["stats:read"], machine_ids=[m.json()["id"]])
    assert client.get("/api/public/fleet/reliability", headers=_bearer(scoped_tok)).status_code == 403


def test_daily_cohorts_streaks_rampup_and_anonymity(client, db, monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_STATS_API_KEY", "test-key")
    _headers, admin = _admin_headers(client, db)
    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    today = now.date()

    # Build 5 machines (meets MIN_COHORT_MACHINES=5) with secret identifying names
    machines = [_make_machine(db, admin.id, f"SecretShop-{i}") for i in range(5)]

    # Machine 0: 8-day streak ending today, 5h/day (hits 1h/2h/4h on day 0!)
    for offset in range(7, -1, -1):
        d = today - timedelta(days=offset)
        db.add(MachineDailyStats(machine_id=machines[0].id, day=d, pieces_seen=1500, distributed=1400, active_seconds=5 * 3600.0))

    # Machines 1..4: day 0 = 30m (200 pcs), day 2 = 3h (1200 pcs), day 4 = 8h (3000 pcs)
    for m in machines[1:]:
        d0 = today - timedelta(days=6)
        db.add(MachineDailyStats(machine_id=m.id, day=d0, pieces_seen=200, distributed=190, active_seconds=1800.0))
        db.add(MachineDailyStats(machine_id=m.id, day=d0 + timedelta(days=2), pieces_seen=1200, distributed=1100, active_seconds=3 * 3600.0))
        db.add(MachineDailyStats(machine_id=m.id, day=d0 + timedelta(days=4), pieces_seen=3000, distributed=2900, active_seconds=8 * 3600.0))

    for m in machines:
        db.add(
            MachineStatsCache(
                machine_id=m.id,
                pieces_seen=4400,
                distributed=4190,
                classified=4190,
                active_seconds=12 * 3600.0,
                computed_at=now,
                distributions={"status": {}, "parts": {}, "colors": {}},
            )
        )
    db.commit()

    ids = [m.id for m in machines]
    rel = fleet_reliability.refresh(db, ids, now=now)
    assert rel["computed_at"] is not None

    # Daily runtime
    dr = rel["daily_runtime"]
    assert dr["machine_days"] == 8 + 4 * 3
    assert dr["days_4h_plus"] == 8 + 4
    assert dr["days_8h_plus"] == 4
    assert dr["max_day_hours"] == 8.0

    # Top cohorts populated because >= 5 machines
    cohort_by_label = {c["label"]: c for c in rel["top_cohorts"]}
    assert "top_10_last_30d" in cohort_by_label
    assert cohort_by_label["top_10_last_30d"]["machine_count"] == 5

    # Streaks: machine 0 has an 8-day active streak ending today
    st = rel["streaks"]
    assert st["longest_days"] == 8
    assert st["longest_hours"] == 40.0
    assert st["streaks_7d_plus"] == 1
    assert st["active_streaks_7d_plus"] == 1

    # Ramp-up: 5 eligible machines; 1 reaches 2h on day 0, 4 reach 2h on day 2 -> median = 2.0
    ru = rel["ramp_up"]
    assert ru["eligible_machines"] == 5
    ms = {m["label"]: m for m in ru["milestones"]}
    assert ms["2h_day"]["reached_machines"] == 5
    assert ms["2h_day"]["median_days"] == 2.0
    assert ms["4h_day"]["median_days"] == 4.0

    # Anonymity check: zero machine names, zero UUIDs, zero owner email in published payload
    serialized = json.dumps(rel)
    assert "SecretShop" not in serialized
    assert "rel-admin@test.com" not in serialized
    for m in machines:
        assert str(m.id) not in serialized

    # Also verify active_machines appears on analytics timeseries
    ts = analytics.get_timeseries(db, ids)
    assert any(row["active_machines"] >= 4 for row in ts)


def test_cohort_omitted_below_k_anonymity_floor(client, db):
    _headers, admin = _admin_headers(client, db)
    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    machines = [_make_machine(db, admin.id, f"Small-{i}") for i in range(3)]
    for m in machines:
        db.add(MachineDailyStats(machine_id=m.id, day=now.date(), pieces_seen=500, distributed=500, active_seconds=7200.0))
    db.commit()

    rel = fleet_reliability.refresh(db, [m.id for m in machines], now=now)
    assert rel["top_cohorts"] == []


def test_continuous_runs_midnight_stitching_and_incremental_cache(client, db, monkeypatch):
    _headers, admin = _admin_headers(client, db)
    now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    m = _make_machine(db, admin.id, "MidnightRunner")

    # One continuous run starting Dec 18 23:08 UTC and running across UTC midnight
    # to Dec 19 00:50 UTC with a 200s (3m20s <= 5m) gap across midnight!
    _add_piece_run(db, m.id, datetime(2026, 12, 18, 23, 8, tzinfo=timezone.utc), count=60, step_s=50.0, local_start=1)
    # Last piece on Dec 18 is at 23:08 + 59*50s = 23:57:10. Next on Dec 19 at 00:00:30 -> gap = 200s (3m20s <= 300s!)
    _add_piece_run(db, m.id, datetime(2026, 12, 19, 0, 0, 30, tzinfo=timezone.utc), count=60, step_s=50.0, local_start=100)
    # Separate run 2 hours later (gap > 300s): 25 pieces at 30s spacing (~12 min)
    _add_piece_run(db, m.id, datetime(2026, 12, 19, 3, 0, tzinfo=timezone.utc), count=25, step_s=30.0, local_start=200)

    db.add(MachineDailyStats(machine_id=m.id, day=date(2026, 12, 18), pieces_seen=60, distributed=60, active_seconds=2950.0))
    db.add(MachineDailyStats(machine_id=m.id, day=date(2026, 12, 19), pieces_seen=85, distributed=85, active_seconds=3670.0))
    db.commit()

    calls = []
    orig = fleet_reliability._day_segments

    def spy(sess, mid, d):
        calls.append((str(mid), d.isoformat()))
        return orig(sess, mid, d)

    monkeypatch.setattr(fleet_reliability, "_day_segments", spy)

    # First pass builds both days
    rel1 = fleet_reliability.refresh(db, [m.id], now=now)
    assert len(calls) == 2
    cr = rel1["continuous_runs"]
    assert cr["total_runs"] == 2
    assert cr["runs_1h_plus"] == 1
    assert cr["max_hours"] >= 1.6  # ~5900s active = 1.64h stitched across midnight!
    assert len(cr["longest_runs"]) == 2
    assert cr["longest_runs"][0]["pieces"] == 120

    # Second pass with unchanged pieces_seen hits cache: ZERO calls to _day_segments!
    calls.clear()
    rel2 = fleet_reliability.refresh(db, [m.id], now=now)
    assert calls == []
    assert rel2["continuous_runs"]["total_runs"] == 2

    # Updating only Dec 19's pieces_seen rebuilds ONLY Dec 19 (not Dec 18!)
    row19 = db.query(MachineDailyStats).filter_by(machine_id=m.id, day=date(2026, 12, 19)).one()
    row19.pieces_seen = 86
    db.commit()
    calls.clear()
    fleet_reliability.refresh(db, [m.id], now=now)
    assert calls == [(str(m.id), "2026-12-19")]


def test_public_stats_ttl_cache_coalesces_requests(client, db, monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_STATS_API_KEY", "test-key")
    monkeypatch.setattr(settings, "PUBLIC_STATS_CACHE_TTL_SECONDS", 30.0)
    public_stats.reset_stats_cache()

    builds = 0
    orig_build = public_stats._build_public_stats

    def counting_build(sess):
        nonlocal builds
        builds += 1
        return orig_build(sess)

    monkeypatch.setattr(public_stats, "_build_public_stats", counting_build)
    try:
        r1 = client.get("/api/public/stats", headers={"X-Stats-Key": "test-key"})
        r2 = client.get("/api/public/stats", headers={"X-Stats-Key": "test-key"})
        assert r1.status_code == 200 and r2.status_code == 200
        assert builds == 1

        public_stats.reset_stats_cache()
        r3 = client.get("/api/public/stats", headers={"X-Stats-Key": "test-key"})
        assert r3.status_code == 200
        assert builds == 2
    finally:
        public_stats.reset_stats_cache()
