"""Fleet reliability & operational proof metrics, computed on a clock and published.

The headline counters on `/stats` say how many pieces the fleet has sorted.
Operators evaluating a machine for commercial use ask different questions:

* **How long do machines actually run?** Distribution of daily active sorting
  hours (1h+, 2h+, 4h+, 8h+, 12h+ days; median, mean, p75, p90, max).
* **Do they run continuously without babysitting?** Uninterrupted sorting runs
  over the trailing 30 days (5-minute idle gap, stitched across UTC midnight),
  their duration distribution, share of total hours spent in 1h+/2h+/4h+ runs,
  and anonymized longest continuous runs.
* **How consistently do active operators run them?** Anonymized top-10 cohort
  averages (trailing 30 days and lifetime) and longest consecutive-day streaks.
* **How quickly does a new machine become useful?** Days from a machine's first
  piece to its first 1h+, 2h+, 4h+, and 1,000-piece sorting day.

**Nothing here runs on a request path.** A worker computes and publishes into
``worker_state``; ``latest(db)`` reads that single JSONB row and never queries
``machine_pieces``.

**Nor does a pass rescan the fleet's history.**
- All-time daily runtime, cohorts, streaks and ramp-up are folded in Python
  from ``machine_daily_stats`` (one tiny row per machine-day) and
  ``machine_stats_cache`` — zero reads of ``machine_pieces``.
- Continuous runs over the trailing 30 days maintain an incremental per-
  ``(machine_id, day)`` segment cache in ``worker_state`` keyed by each day's
  ``pieces_seen``. A pass only queries ``machine_pieces`` via the
  ``(machine_id, seen_at)`` index for days whose piece count changed since the
  previous pass (typically today's active machines: a handful of days), and
  drops days older than the 30-day window.

**Anonymous by construction.** No machine ID, machine name, owner handle,
Discord ID, or per-machine timestamp ever appears in the published payload.
Cohort summaries enforce a minimum cohort size (``MIN_COHORT_MACHINES``) so a
small fleet cannot single out one operator.
"""

from __future__ import annotations

import logging
import threading
from datetime import date, datetime, time, timedelta, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models.machine import Machine
from app.models.machine_daily_stats import MachineDailyStats
from app.models.machine_piece import MachinePiece
from app.models.machine_stats_cache import MachineStatsCache
from app.services import worker_state
from app.services.periodic import PeriodicWorker
from app.services.piece_days import ACTIVE_GAP_IDLE_S

logger = logging.getLogger(__name__)

_PUBLISHED_AS = "fleet_reliability"
_DAY_CACHE_KEY = "fleet_reliability_day_cache"

# Continuous run parameters: gaps up to 5 minutes (bucket top-up, brief pause)
# stay part of the same continuous run; active_seconds within a run still uses
# ACTIVE_GAP_IDLE_S (60s) so active hours match the rest of Hive.
SESSION_GAP_IDLE_S = 300.0
SESSION_MIN_PIECES = 20
CONTINUOUS_WINDOW_DAYS = 30

# Minimum daily active sorting time for a "real sorting day" or a streak day.
REAL_DAY_MIN_SECONDS = 1800.0  # 30 minutes
REAL_RUN_MIN_SECONDS = 1800.0  # 30 minutes

# Minimum lifetime pieces for a machine to be included in ramp-up stats
# (matches ACTIVE_MACHINE_MIN_PIECES in routers/public_stats.py).
ELIGIBLE_MACHINE_MIN_PIECES = 100

# k-anonymity floor for cohort averages (e.g. top-10 cohorts).
MIN_COHORT_MACHINES = 5
TOP_COHORT_SIZE = 10

# Number of anonymized longest continuous runs to expose.
LONGEST_RUNS_LIMIT = 10

# Bound cold-start work per pass so a huge backlog never holds a worker thread
# indefinitely; subsequent passes catch up automatically.
MAX_UNCACHED_DAYS_PER_PASS = 600

_DAILY_BUCKETS = (
    ("<1h", 0, 3600),
    ("1-2h", 3600, 7200),
    ("2-4h", 7200, 14400),
    ("4-8h", 14400, 28800),
    ("8-12h", 28800, 43200),
    ("12h+", 43200, 0),
)

_RUN_BUCKETS = (
    ("<30m", 0, 1800),
    ("30m-1h", 1800, 3600),
    ("1-2h", 3600, 7200),
    ("2-4h", 7200, 14400),
    ("4-8h", 14400, 28800),
    ("8h+", 28800, 0),
)

_RAMP_DAY_BUCKETS = (
    ("Same day", 0, 1),
    ("1 day", 1, 2),
    ("2-3 days", 2, 4),
    ("4-7 days", 4, 8),
    ("8-14 days", 8, 15),
    ("15+ days", 15, 0),
)

_lock = threading.Lock()


def latest(db: Session) -> dict[str, Any]:
    """The last published reliability summary. Never computes on a request path."""
    return worker_state.published(db, _PUBLISHED_AS) or {**_empty(), "computed_at": None}


def refresh(db: Session, machine_ids: list[Any], *, now: datetime | None = None) -> dict[str, Any]:
    """Recompute reliability metrics (incrementally for continuous runs) and publish."""
    ref_now = now or datetime.now(timezone.utc)
    with _lock:
        computed = _compute(db, machine_ids, ref_now)
    computed["computed_at"] = ref_now.isoformat()
    worker_state.publish(db, _PUBLISHED_AS, computed)
    return computed


def _empty() -> dict[str, Any]:
    return {
        "window_days": CONTINUOUS_WINDOW_DAYS,
        "session_gap_seconds": int(SESSION_GAP_IDLE_S),
        "daily_runtime": {
            "machine_days": 0,
            "days_1h_plus": 0,
            "days_2h_plus": 0,
            "days_4h_plus": 0,
            "days_8h_plus": 0,
            "days_12h_plus": 0,
            "mean_hours": 0.0,
            "median_hours": 0.0,
            "p75_hours": 0.0,
            "p90_hours": 0.0,
            "max_day_hours": 0.0,
            "real_day_min_seconds": int(REAL_DAY_MIN_SECONDS),
            "real_day_mean_hours": 0.0,
            "real_day_median_hours": 0.0,
            "buckets": _empty_buckets(_DAILY_BUCKETS),
        },
        "continuous_runs": {
            "window_days": CONTINUOUS_WINDOW_DAYS,
            "session_gap_seconds": int(SESSION_GAP_IDLE_S),
            "min_pieces": SESSION_MIN_PIECES,
            "total_runs": 0,
            "runs_30m_plus": 0,
            "runs_1h_plus": 0,
            "runs_2h_plus": 0,
            "runs_4h_plus": 0,
            "runs_8h_plus": 0,
            "mean_hours": 0.0,
            "median_hours": 0.0,
            "p75_hours": 0.0,
            "p90_hours": 0.0,
            "max_hours": 0.0,
            "real_run_min_seconds": int(REAL_RUN_MIN_SECONDS),
            "real_run_mean_hours": 0.0,
            "real_run_median_hours": 0.0,
            "real_run_p75_hours": 0.0,
            "real_run_p90_hours": 0.0,
            "share_hours_1h_plus": 0.0,
            "share_hours_2h_plus": 0.0,
            "share_hours_4h_plus": 0.0,
            "buckets": _empty_buckets(_RUN_BUCKETS),
            "longest_runs": [],
        },
        "top_cohorts": [],
        "streaks": {
            "min_daily_seconds": int(REAL_DAY_MIN_SECONDS),
            "longest_days": 0,
            "longest_hours": 0.0,
            "longest_avg_hours_per_day": 0.0,
            "streaks_7d_plus": 0,
            "streaks_14d_plus": 0,
            "streaks_30d_plus": 0,
            "active_streaks_7d_plus": 0,
        },
        "ramp_up": {
            "eligible_machines": 0,
            "milestones": [],
            "days_to_2h_buckets": _empty_day_buckets(_RAMP_DAY_BUCKETS),
        },
    }


def _empty_buckets(specs: tuple[tuple[str, int, int], ...]) -> list[dict[str, Any]]:
    return [
        {
            "label": label,
            "min_seconds": lo,
            "max_seconds": hi,
            "count": 0,
            "total_seconds": 0.0,
            "total_pieces": 0,
        }
        for label, lo, hi in specs
    ]


def _empty_day_buckets(specs: tuple[tuple[str, int, int], ...]) -> list[dict[str, Any]]:
    return [
        {
            "label": label,
            "min_seconds": lo * 86400,
            "max_seconds": hi * 86400,
            "count": 0,
            "total_seconds": 0.0,
            "total_pieces": 0,
        }
        for label, lo, hi in specs
    ]


def _percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = (len(sorted_vals) - 1) * p
    lo = int(idx)
    hi = min(len(sorted_vals) - 1, lo + 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (idx - lo)


def _bucket_index(value: float, specs: tuple[tuple[str, int, int], ...]) -> int:
    for i, (_label, lo, hi) in enumerate(specs):
        if hi == 0:
            if value >= lo:
                return i
        elif lo <= value < hi:
            return i
    return len(specs) - 1


def _utc_epoch(dt: datetime) -> float:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _day_segments(db: Session, machine_id: Any, day: date) -> list[list[float | int]]:
    """Collapse one machine-day's piece timestamps into continuous segments.

    Uses the (machine_id, seen_at) index for a single UTC day. Each segment is
    stored as ``[start_epoch, end_epoch, active_seconds, pieces]`` so adjacent
    days can be stitched across UTC midnight without re-reading pieces.
    """
    start = datetime.combine(day, time.min, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    rows = db.execute(
        select(MachinePiece.seen_at)
        .where(
            MachinePiece.machine_id == machine_id,
            MachinePiece.seen_at >= start,
            MachinePiece.seen_at < end,
        )
        .order_by(MachinePiece.seen_at)
    ).all()
    if not rows:
        return []

    segments: list[list[float | int]] = []
    seg_start = _utc_epoch(rows[0][0])
    seg_end = seg_start
    seg_active = 0.0
    seg_pieces = 1
    for (seen_at,) in rows[1:]:
        ts = _utc_epoch(seen_at)
        gap = ts - seg_end
        if gap <= SESSION_GAP_IDLE_S:
            if 0 < gap <= ACTIVE_GAP_IDLE_S:
                seg_active += gap
            seg_end = ts
            seg_pieces += 1
        else:
            segments.append([round(seg_start, 3), round(seg_end, 3), round(seg_active, 2), seg_pieces])
            seg_start = ts
            seg_end = ts
            seg_active = 0.0
            seg_pieces = 1
    segments.append([round(seg_start, 3), round(seg_end, 3), round(seg_active, 2), seg_pieces])
    return segments


def _load_day_cache(db: Session) -> dict[str, dict[str, Any]]:
    row = worker_state._get(db, _DAY_CACHE_KEY)
    if row is None or not isinstance(row.payload, dict):
        return {}
    return dict(row.payload)


def _save_day_cache(db: Session, cache: dict[str, dict[str, Any]]) -> None:
    worker_state._put(db, _DAY_CACHE_KEY, cache)


def _compute_continuous_runs(
    db: Session,
    daily_rows: list[Any],
    cutoff_day: date,
) -> dict[str, Any]:
    """Compute 30-day continuous run metrics using the incremental per-day cache."""
    window_rows = [r for r in daily_rows if r.day >= cutoff_day and (r.pieces_seen or 0) > 0]
    cache = _load_day_cache(db)
    cutoff_iso = cutoff_day.isoformat()

    # Evict stale days outside the rolling window so the cache stays compact.
    pruned: dict[str, dict[str, Any]] = {}
    for key, entry in cache.items():
        if isinstance(entry, dict) and entry.get("day", "") >= cutoff_iso:
            pruned[key] = entry
    cache_dirty = len(pruned) != len(cache)
    cache = pruned

    rebuilt = 0
    by_machine: dict[str, list[tuple[date, list[list[float | int]]]]] = {}

    for r in window_rows:
        mid_str = str(r.machine_id)
        day_iso = r.day.isoformat()
        key = f"{mid_str}:{day_iso}"
        pieces = int(r.pieces_seen or 0)
        cached = cache.get(key)
        if cached is not None and cached.get("pieces") == pieces:
            segments = cached.get("segments") or []
        elif rebuilt < MAX_UNCACHED_DAYS_PER_PASS:
            segments = _day_segments(db, r.machine_id, r.day)
            cache[key] = {"day": day_iso, "pieces": pieces, "segments": segments}
            rebuilt += 1
            cache_dirty = True
        else:
            segments = cached.get("segments") if cached is not None else []
        if segments:
            by_machine.setdefault(mid_str, []).append((r.day, segments))

    if cache_dirty:
        _save_day_cache(db, cache)

    # Stitch segments across UTC midnight per machine.
    runs: list[tuple[float, float, int]] = []  # (active_s, wall_s, pieces)
    for _mid, day_entries in by_machine.items():
        day_entries.sort(key=lambda item: item[0])
        cur_start: float | None = None
        cur_end: float | None = None
        cur_active = 0.0
        cur_pieces = 0
        for _day, segments in day_entries:
            for seg in segments:
                s_start, s_end, s_active, s_pieces = float(seg[0]), float(seg[1]), float(seg[2]), int(seg[3])
                if cur_start is None:
                    cur_start, cur_end, cur_active, cur_pieces = s_start, s_end, s_active, s_pieces
                else:
                    gap = s_start - cur_end  # type: ignore[operator]
                    if gap <= SESSION_GAP_IDLE_S:
                        if 0 < gap <= ACTIVE_GAP_IDLE_S:
                            cur_active += gap
                        cur_active += s_active
                        cur_end = max(cur_end, s_end)  # type: ignore[type-var]
                        cur_pieces += s_pieces
                    else:
                        if cur_pieces >= SESSION_MIN_PIECES:
                            runs.append((cur_active, max(0.0, cur_end - cur_start), cur_pieces))  # type: ignore[operator]
                        cur_start, cur_end, cur_active, cur_pieces = s_start, s_end, s_active, s_pieces
        if cur_start is not None and cur_pieces >= SESSION_MIN_PIECES:
            runs.append((cur_active, max(0.0, cur_end - cur_start), cur_pieces))  # type: ignore[operator]

    buckets = _empty_buckets(_RUN_BUCKETS)
    for active_s, _wall_s, pcs in runs:
        idx = _bucket_index(active_s, _RUN_BUCKETS)
        buckets[idx]["count"] += 1
        buckets[idx]["total_seconds"] = round(buckets[idx]["total_seconds"] + active_s, 1)
        buckets[idx]["total_pieces"] += pcs

    if not runs:
        return _empty()["continuous_runs"]

    active_h = sorted(a / 3600.0 for a, _w, _p in runs)
    real_h = [h for h in active_h if h >= REAL_RUN_MIN_SECONDS / 3600.0]
    total_h = sum(active_h)

    longest = sorted(runs, key=lambda r: r[0], reverse=True)[:LONGEST_RUNS_LIMIT]
    return {
        "window_days": CONTINUOUS_WINDOW_DAYS,
        "session_gap_seconds": int(SESSION_GAP_IDLE_S),
        "min_pieces": SESSION_MIN_PIECES,
        "total_runs": len(runs),
        "runs_30m_plus": len(real_h),
        "runs_1h_plus": sum(1 for h in active_h if h >= 1.0),
        "runs_2h_plus": sum(1 for h in active_h if h >= 2.0),
        "runs_4h_plus": sum(1 for h in active_h if h >= 4.0),
        "runs_8h_plus": sum(1 for h in active_h if h >= 8.0),
        "mean_hours": round(total_h / len(active_h), 2),
        "median_hours": round(_percentile(active_h, 0.5), 2),
        "p75_hours": round(_percentile(active_h, 0.75), 2),
        "p90_hours": round(_percentile(active_h, 0.9), 2),
        "max_hours": round(active_h[-1], 2),
        "real_run_min_seconds": int(REAL_RUN_MIN_SECONDS),
        "real_run_mean_hours": round(sum(real_h) / len(real_h), 2) if real_h else 0.0,
        "real_run_median_hours": round(_percentile(real_h, 0.5), 2) if real_h else 0.0,
        "real_run_p75_hours": round(_percentile(real_h, 0.75), 2) if real_h else 0.0,
        "real_run_p90_hours": round(_percentile(real_h, 0.9), 2) if real_h else 0.0,
        "share_hours_1h_plus": round(sum(h for h in active_h if h >= 1.0) / total_h, 4) if total_h > 0 else 0.0,
        "share_hours_2h_plus": round(sum(h for h in active_h if h >= 2.0) / total_h, 4) if total_h > 0 else 0.0,
        "share_hours_4h_plus": round(sum(h for h in active_h if h >= 4.0) / total_h, 4) if total_h > 0 else 0.0,
        "buckets": buckets,
        "longest_runs": [
            {
                "active_hours": round(a / 3600.0, 2),
                "wall_hours": round(w / 3600.0, 2),
                "pieces": pcs,
            }
            for a, w, pcs in longest
        ],
    }


def _build_cohort(
    label: str,
    window_days: int,
    per_machine: list[dict[str, Any]],
) -> dict[str, Any] | None:
    if len(per_machine) < MIN_COHORT_MACHINES:
        return None
    top = sorted(per_machine, key=lambda m: m["hours"], reverse=True)[:TOP_COHORT_SIZE]
    n = len(top)
    total_hours = sum(m["hours"] for m in top)
    total_pieces = sum(m["pieces"] for m in top)
    total_active_days = sum(m["days"] for m in top)
    per_machine_avg_day_h = sorted(m["hours"] / m["days"] for m in top if m["days"] > 0)
    return {
        "label": label,
        "machine_count": n,
        "window_days": window_days,
        "total_hours": round(total_hours, 1),
        "total_pieces": int(total_pieces),
        "avg_active_days": round(total_active_days / n, 1),
        "avg_hours_per_active_day": round(sum(per_machine_avg_day_h) / len(per_machine_avg_day_h), 2)
        if per_machine_avg_day_h
        else 0.0,
        "median_hours_per_active_day": round(_percentile(per_machine_avg_day_h, 0.5), 2)
        if per_machine_avg_day_h
        else 0.0,
        "avg_hours_per_calendar_day": round(total_hours / (n * window_days), 2) if window_days > 0 else 0.0,
        "days_4h_plus": sum(m["days_4h"] for m in top),
        "days_8h_plus": sum(m["days_8h"] for m in top),
    }


def _compute(db: Session, machine_ids: list[Any], now: datetime) -> dict[str, Any]:
    if not machine_ids:
        return _empty()

    daily_rows = (
        db.query(MachineDailyStats)
        .filter(MachineDailyStats.machine_id.in_(machine_ids))
        .order_by(MachineDailyStats.machine_id, MachineDailyStats.day)
        .all()
    )
    if not daily_rows:
        return _empty()

    today = now.date()
    cutoff_30d = today - timedelta(days=CONTINUOUS_WINDOW_DAYS - 1)

    # 1. Daily runtime distribution across all machine-days
    daily_buckets = _empty_buckets(_DAILY_BUCKETS)
    all_day_h: list[float] = []
    real_day_h: list[float] = []
    by_machine_all: dict[str, list[Any]] = {}
    by_machine_30d: dict[str, list[Any]] = {}

    for r in daily_rows:
        act = float(r.active_seconds or 0.0)
        pcs = int(r.pieces_seen or 0)
        h = act / 3600.0
        all_day_h.append(h)
        if act >= REAL_DAY_MIN_SECONDS:
            real_day_h.append(h)
        bidx = _bucket_index(act, _DAILY_BUCKETS)
        daily_buckets[bidx]["count"] += 1
        daily_buckets[bidx]["total_seconds"] = round(daily_buckets[bidx]["total_seconds"] + act, 1)
        daily_buckets[bidx]["total_pieces"] += pcs

        mid = str(r.machine_id)
        by_machine_all.setdefault(mid, []).append(r)
        if r.day >= cutoff_30d:
            by_machine_30d.setdefault(mid, []).append(r)

    all_day_h.sort()
    real_day_h.sort()
    daily_runtime = {
        "machine_days": len(all_day_h),
        "days_1h_plus": sum(1 for h in all_day_h if h >= 1.0),
        "days_2h_plus": sum(1 for h in all_day_h if h >= 2.0),
        "days_4h_plus": sum(1 for h in all_day_h if h >= 4.0),
        "days_8h_plus": sum(1 for h in all_day_h if h >= 8.0),
        "days_12h_plus": sum(1 for h in all_day_h if h >= 12.0),
        "mean_hours": round(sum(all_day_h) / len(all_day_h), 2),
        "median_hours": round(_percentile(all_day_h, 0.5), 2),
        "p75_hours": round(_percentile(all_day_h, 0.75), 2),
        "p90_hours": round(_percentile(all_day_h, 0.9), 2),
        "max_day_hours": round(all_day_h[-1], 2),
        "real_day_min_seconds": int(REAL_DAY_MIN_SECONDS),
        "real_day_mean_hours": round(sum(real_day_h) / len(real_day_h), 2) if real_day_h else 0.0,
        "real_day_median_hours": round(_percentile(real_day_h, 0.5), 2) if real_day_h else 0.0,
        "buckets": daily_buckets,
    }

    # 2. Anonymized top-10 cohorts (last 30d and all-time)
    def _summarize_machines(grouped: dict[str, list[Any]]) -> list[dict[str, Any]]:
        out = []
        for rows in grouped.values():
            hours = sum(float(r.active_seconds or 0.0) for r in rows) / 3600.0
            pieces = sum(int(r.pieces_seen or 0) for r in rows)
            if hours <= 0:
                continue
            out.append(
                {
                    "hours": hours,
                    "pieces": pieces,
                    "days": len(rows),
                    "days_4h": sum(1 for r in rows if (r.active_seconds or 0.0) >= 14400.0),
                    "days_8h": sum(1 for r in rows if (r.active_seconds or 0.0) >= 28800.0),
                }
            )
        return out

    top_cohorts = []
    for cohort in (
        _build_cohort("top_10_last_30d", CONTINUOUS_WINDOW_DAYS, _summarize_machines(by_machine_30d)),
        _build_cohort("top_10_all_time", 0, _summarize_machines(by_machine_all)),
    ):
        if cohort is not None:
            top_cohorts.append(cohort)

    # 3. Consecutive-day sorting streaks (days with >= REAL_DAY_MIN_SECONDS active)
    longest_days = 0
    longest_hours = 0.0
    streaks_7 = 0
    streaks_14 = 0
    streaks_30 = 0
    active_streaks_7 = 0
    recent_end = today - timedelta(days=1)

    for rows in by_machine_all.values():
        real_rows = [r for r in rows if (r.active_seconds or 0.0) >= REAL_DAY_MIN_SECONDS]
        if not real_rows:
            continue
        cur_days = 1
        cur_sec = float(real_rows[0].active_seconds or 0.0)
        prev_day = real_rows[0].day
        segments_done: list[tuple[int, float, date]] = []
        for r in real_rows[1:]:
            if (r.day - prev_day).days == 1:
                cur_days += 1
                cur_sec += float(r.active_seconds or 0.0)
            else:
                segments_done.append((cur_days, cur_sec, prev_day))
                cur_days = 1
                cur_sec = float(r.active_seconds or 0.0)
            prev_day = r.day
        segments_done.append((cur_days, cur_sec, prev_day))
        for s_days, s_sec, s_end in segments_done:
            s_hrs = s_sec / 3600.0
            if s_days > longest_days or (s_days == longest_days and s_hrs > longest_hours):
                longest_days = s_days
                longest_hours = s_hrs
            if s_days >= 7:
                streaks_7 += 1
                if s_end >= recent_end:
                    active_streaks_7 += 1
            if s_days >= 14:
                streaks_14 += 1
            if s_days >= 30:
                streaks_30 += 1

    streaks = {
        "min_daily_seconds": int(REAL_DAY_MIN_SECONDS),
        "longest_days": longest_days,
        "longest_hours": round(longest_hours, 1),
        "longest_avg_hours_per_day": round(longest_hours / longest_days, 2) if longest_days > 0 else 0.0,
        "streaks_7d_plus": streaks_7,
        "streaks_14d_plus": streaks_14,
        "streaks_30d_plus": streaks_30,
        "active_streaks_7d_plus": active_streaks_7,
    }

    # 4. Ramp-up time: days from first sorting day to useful multi-hour sorting
    cached_pieces = {
        str(mid): int(pcs or 0)
        for mid, pcs in db.query(MachineStatsCache.machine_id, MachineStatsCache.pieces_seen)
        .filter(MachineStatsCache.machine_id.in_(machine_ids))
        .all()
    }
    eligible_ids = []
    for mid, rows in by_machine_all.items():
        total_pcs = max(cached_pieces.get(mid, 0), sum(int(r.pieces_seen or 0) for r in rows))
        if total_pcs > ELIGIBLE_MACHINE_MIN_PIECES:
            eligible_ids.append(mid)

    milestone_specs = (
        ("1h_day", lambda r: (r.active_seconds or 0.0) >= 3600.0),
        ("2h_day", lambda r: (r.active_seconds or 0.0) >= 7200.0),
        ("4h_day", lambda r: (r.active_seconds or 0.0) >= 14400.0),
        ("1k_piece_day", lambda r: (r.pieces_seen or 0) >= 1000),
    )
    milestones_out = []
    days_to_2h_vals: list[int] = []
    eligible_n = len(eligible_ids)

    for label, pred in milestone_specs:
        deltas: list[int] = []
        for mid in eligible_ids:
            rows = by_machine_all[mid]
            first_day = rows[0].day
            hit = next((r.day for r in rows if pred(r)), None)
            if hit is not None:
                deltas.append(max(0, (hit - first_day).days))
        deltas.sort()
        if label == "2h_day":
            days_to_2h_vals = deltas
        f_deltas = [float(d) for d in deltas]
        milestones_out.append(
            {
                "label": label,
                "reached_machines": len(deltas),
                "eligible_machines": eligible_n,
                "reached_share": round(len(deltas) / eligible_n, 4) if eligible_n > 0 else 0.0,
                "median_days": round(_percentile(f_deltas, 0.5), 1) if f_deltas else 0.0,
                "mean_days": round(sum(f_deltas) / len(f_deltas), 1) if f_deltas else 0.0,
                "p25_days": round(_percentile(f_deltas, 0.25), 1) if f_deltas else 0.0,
                "p75_days": round(_percentile(f_deltas, 0.75), 1) if f_deltas else 0.0,
            }
        )

    ramp_buckets = _empty_day_buckets(_RAMP_DAY_BUCKETS)
    for d in days_to_2h_vals:
        idx = _bucket_index(float(d), _RAMP_DAY_BUCKETS)
        ramp_buckets[idx]["count"] += 1

    ramp_up = {
        "eligible_machines": eligible_n,
        "milestones": milestones_out,
        "days_to_2h_buckets": ramp_buckets,
    }

    # 5. Continuous runs (30d rolling, incremental per-day cache)
    continuous_runs = _compute_continuous_runs(db, daily_rows, cutoff_30d)

    return {
        "window_days": CONTINUOUS_WINDOW_DAYS,
        "session_gap_seconds": int(SESSION_GAP_IDLE_S),
        "daily_runtime": daily_runtime,
        "continuous_runs": continuous_runs,
        "top_cohorts": top_cohorts,
        "streaks": streaks,
        "ramp_up": ramp_up,
    }


def _refresh_pass() -> dict[str, Any]:
    """One pass over every non-archived machine."""
    db = SessionLocal()
    try:
        ids = [mid for (mid,) in db.query(Machine.id).filter(Machine.archived_at.is_(None)).all()]
        answer = refresh(db, ids)
        return {
            "last_run_machine_days": answer["daily_runtime"]["machine_days"],
            "last_run_continuous_runs": answer["continuous_runs"]["total_runs"],
        }
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


_WORKER: PeriodicWorker | None = None
_WORKER_LOCK = threading.Lock()


def get_fleet_reliability_worker() -> PeriodicWorker:
    global _WORKER
    if _WORKER is None:
        with _WORKER_LOCK:
            if _WORKER is None:
                _WORKER = PeriodicWorker(
                    "fleet-reliability-worker",
                    _refresh_pass,
                    lambda: max(60.0, float(settings.FLEET_RELIABILITY_REFRESH_INTERVAL_MINUTES) * 60.0),
                    run_at_start=True,
                )
    return _WORKER


__all__ = [
    "latest",
    "refresh",
    "get_fleet_reliability_worker",
]
