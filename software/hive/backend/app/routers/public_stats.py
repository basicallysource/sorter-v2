"""Service-to-service fleet reporting, in two tiers.

**`GET /stats` is the anonymous tier** (scope `stats:read`): fleet-wide
aggregates — totals, a daily time-series, distributions — with no machine and
no person in the payload. This is what a consumer that is itself public may
hold: the website's headline numbers, a widget, anything cached at an edge.

**`GET /contributors` is the people tier** (scope `contributors:read`): who
has been labelling and reviewing, over four windows, with a linked Discord
identity where that person linked one. A third scope rather than reusing
`fleet:read`, because machine owners and contributors are different
populations and a key that should see one has no business seeing the other.

**`GET /fleet` is the identified tier** (scope `fleet:read`): the roster. Which
machines exist, how much each has sorted, and the owner's Discord where that
owner linked one. Only for consumers whose credential is kept as well as the
data is — the balloon box, Spencer's phone — never a public website.

**`GET /fleet/anon` is the de-identified roster** (scope `fleet:anon`): the same
machines and the same counts with every handle back to a person taken out — no
owner, no owner-chosen name, no real machine id, and a date rather than a
timestamp. For a consumer that repeats what it reads to strangers, where the
safety has to be in the payload rather than in a promise about how the payload
gets used. It is a scope of its own and not a flag on `fleet:read`, so a
consumer that should only ever see this view cannot hold a credential that asks
for the other one.

**`GET /fleet/detail` is the operator tier** (scope `fleet:detail`): the
identified roster with everything running the fleet takes added to each row —
software, hardware, health, sorting profile, uploads, daily history — plus the
status reports of sorters that name no machine here. For a consumer that works
for the operator and no one else. It still carries no address, hardware serial
or contact detail; `services/fleet_detail.py` says what is left out and why.

**`GET /fleet/mass` is in the anonymous tier** (scope `stats:read`): what the
fleet has sorted by weight rather than by count. No machine and no person in
it, so it belongs beside `/stats` — the consumer drawing the headline counter is
the one that wants this next to it.

**`GET /fleet/reliability` is in the anonymous tier** (scope `stats:read`):
fleet-wide runtime hours, continuous-run distributions, anonymized top-cohort
averages, streaks, and ramp-up times. Served from the worker's published
snapshot (also carried on `/stats` under `reliability`) with no per-machine
identifiers and no computation on the request path.

The split is enforced by SCOPE and not by convention, which is the whole point:
a key minted for the website carries `stats:read` alone and is refused the
roster, so leaking it costs aggregates rather than a list of owners. Every tier
additionally requires the key's owner to be an admin and the key to be
unconstrained; a machine-scoped key is strictly less powerful than its owner
and must not read fleet-wide anything. Those two conditions live in
`deps.resolve_public_scopes` so an endpoint here cannot forget one.

The parts catalog is the sibling surface, in `routers/public_catalog.py`.

Legacy: the `settings.PUBLIC_STATS_API_KEY` shared secret, presented as
`Authorization: Bearer <key>` or `X-Stats-Key: <key>`. It opens the ANONYMOUS
tier only — it predates the split, it is shared rather than per-consumer, and
it must never be a way around the scope that protects the roster. Kept until
every consumer holds a scoped key; delete the env var and the legacy branch
below after cutover.
"""

import hashlib
import hmac
import threading
import time
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.config import settings
from app.deps import (
    API_KEY_PREFIX,
    API_KEY_SCOPE_CONTRIBUTORS_READ,
    API_KEY_SCOPE_FLEET_ANON,
    API_KEY_SCOPE_FLEET_DETAIL,
    API_KEY_SCOPE_FLEET_READ,
    API_KEY_SCOPE_STATS_READ,
    get_db,
    presented_bearer_key,
    require_public_scope,
    resolve_public_scopes,
)
from app.models.machine import Machine
from app.models.machine_daily_stats import MachineDailyStats
from app.models.machine_piece import MachinePiece
from app.models.machine_stats_cache import MachineStatsCache
from app.models.user import User
from app.models.user_identity import UserIdentity
from app.services import analytics, fleet_detail, fleet_mass, fleet_records, fleet_reliability, leaderboard, machine_stats

router = APIRouter(prefix="/api/public", tags=["public-stats"])

# The sorter fleet's local zone. The daily table buckets by UTC date, which makes
# "today" roll over mid-afternoon local time; the widget's UTC/local mismatch then
# showed 0 all evening. We additionally expose the day-in-progress and its piece
# count in this zone so the client can label a real local calendar day. Keep in
# sync with the widget's `SorterStats.sorterTimeZone`.
PUBLIC_STATS_LOCAL_TZ = "America/Los_Angeles"

# Lifetime pieces above which a machine is a REAL machine rather than a row in
# the machines table.
#
# Registering is free and a registration proves nothing: a bench that was
# powered on once, a duplicate somebody made while setting up, a unit that
# never got past its first bag. Counting those in "the fleet" inflates the
# denominator with machines that have never sorted anything, which makes every
# ratio built on it — how many are live, how many owners have claimed theirs —
# read worse than the truth and mean less than it should.
#
# 100 pieces is roughly one real run. It is deliberately low: the bar is "this
# thing has actually sorted", not "this thing is impressive". Consumers get
# BOTH counts and choose which to say — see the two counters on /fleet.
#
# Lowered from 250 on 2026-09-18. One cutoff can only ever be somebody's
# judgement, which is why `/stats` now carries the whole ladder
# (`analytics.MACHINE_PIECE_THRESHOLDS`) and a consumer picks its own rung.
# This constant survives as the default for the two roster endpoints, where a
# boolean per machine is more useful than a distribution.
ACTIVE_MACHINE_MIN_PIECES = 100


def require_stats_key(
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
    x_stats_key: str | None = Header(default=None),
) -> None:
    """The anonymous tier: aggregates only, so the legacy secret still opens it.

    Every tier above this one is `require_public_scope` and nothing else — a
    shared secret cannot be revoked for one consumer or narrowed to one tier, so
    letting it stand in for a scope would undo the split it predates. This
    endpoint keeps it only until the last consumer holds a scoped key.
    """
    presented = presented_bearer_key(authorization, x_stats_key)
    if presented.startswith(API_KEY_PREFIX):
        if API_KEY_SCOPE_STATS_READ not in resolve_public_scopes(db, presented):
            raise HTTPException(
                status_code=403,
                detail=f"API key is missing required scopes: {API_KEY_SCOPE_STATS_READ}",
            )
        return
    # Legacy shared secret — delete once every consumer holds a scoped key.
    configured = (settings.PUBLIC_STATS_API_KEY or "").strip()
    if not configured:
        raise HTTPException(status_code=503, detail="Public stats API is not configured")
    if not presented or not hmac.compare_digest(presented, configured):
        raise HTTPException(status_code=401, detail="Invalid stats API key")


require_contributors_key = require_public_scope(API_KEY_SCOPE_CONTRIBUTORS_READ)
require_fleet_key = require_public_scope(API_KEY_SCOPE_FLEET_READ)
require_fleet_anon_key = require_public_scope(API_KEY_SCOPE_FLEET_ANON)
require_fleet_detail_key = require_public_scope(API_KEY_SCOPE_FLEET_DETAIL)


# Short single-flight in-process cache for `/api/public/stats`. Even though
# `/stats` folds cached tables rather than scanning machine_pieces, folding
# every machine's part/color maps still costs ~1s of Python CPU. A brief TTL
# with a single-flight lock guarantees overlapping polls share one fold.
_stats_cache_lock = threading.Lock()
_stats_cache_payload: dict | None = None
_stats_cache_expires_at: float = 0.0


def reset_stats_cache() -> None:
    """Drop the in-process `/api/public/stats` TTL cache. For tests."""
    global _stats_cache_payload, _stats_cache_expires_at
    with _stats_cache_lock:
        _stats_cache_payload = None
        _stats_cache_expires_at = 0.0


def _build_public_stats(db: Session) -> dict:
    ids = [mid for (mid,) in db.query(Machine.id).filter(Machine.archived_at.is_(None)).all()]
    data = analytics.get_analytics(db, ids)
    return {
        "scope": {"kind": "all", "label": "All machines", "machine_count": len(ids)},
        "last_24h_pieces": _rolling_24h_pieces(db, ids),
        **_local_day_in_progress(db, ids),
        **data,
        # Weight and reliability, from their workers' last passes. Read and not
        # computed: this endpoint is polled continuously and both belong on a
        # clock. `computed_at` is null until the first pass lands.
        "mass": fleet_mass.latest(db),
        "reliability": fleet_reliability.latest(db),
    }


@router.get("/stats", dependencies=[Depends(require_stats_key)])
def get_public_stats(db: Session = Depends(get_db)):
    """Aggregate analytics across every non-archived machine — the same block the
    admin all-machines dashboard renders, minus any per-owner PII.

    This is the most-called endpoint hive has: the website's live counter polls
    it on a cadence, and multiple services can hit it concurrently. It is a fold
    over cached rows plus indexed range counts, shielded by a short single-flight
    in-process TTL cache (`PUBLIC_STATS_CACHE_TTL_SECONDS`) so concurrent polls
    never stampede Postgres or CPU. See `services/analytics` for why.
    """
    global _stats_cache_payload, _stats_cache_expires_at
    ttl = float(settings.PUBLIC_STATS_CACHE_TTL_SECONDS or 0.0)
    if ttl <= 0:
        return _build_public_stats(db)
    now = time.monotonic()
    if _stats_cache_payload is not None and now < _stats_cache_expires_at:
        return _stats_cache_payload
    with _stats_cache_lock:
        now = time.monotonic()
        if _stats_cache_payload is not None and now < _stats_cache_expires_at:
            return _stats_cache_payload
        payload = _build_public_stats(db)
        _stats_cache_payload = payload
        _stats_cache_expires_at = time.monotonic() + ttl
        return payload


@router.get("/fleet", dependencies=[Depends(require_fleet_key)])
def get_public_fleet(db: Session = Depends(get_db)):
    """The fleet roster: every non-archived machine, what it has sorted, and the
    owner's Discord identity attached only when that owner has linked one.

    Linking Discord is the opt-in — an unlinked owner appears as an anonymous
    machine, and no other owner field is ever served here (no email, no user id,
    no display name), so an unlinked owner is not merely unnamed but absent.

    The per-machine lifetime counters come from machine_stats_cache, which a
    worker refreshes hourly; reading them costs one indexed table scan rather
    than a recompute over machine_pieces. The trailing-hour and trailing-24h
    counts are computed live off the (machine_id, seen_at) index, because they
    are what a consumer uses to say whether a machine is working RIGHT NOW and
    an hour-stale answer to that is a wrong one. The 30-day count is the one a
    leaderboard should rank on: a day is too short to mean much and a lifetime
    total is the same order forever. It is the last 30 UTC days, today
    included, summed from the worker's daily table plus the pieces seen since
    its last pass, so a month costs what an hour does.

    Every non-archived machine is listed, each flagged `is_active` against
    ACTIVE_MACHINE_MIN_PIECES, and both counts are returned. Filtering here
    would be the wrong call — a consumer that wants to know how many
    registrations exist can still ask — but `active_machine_count` is the
    number meant for people, and the balloon board says only that one.
    """
    return _roster(db)


def _roster(db: Session) -> dict:
    """The identified roster. `/fleet` serves this; `/fleet/anon` projects it.

    One builder for both so the counts cannot drift apart: a de-identified view
    assembled by its own query would eventually disagree with this one about
    how many machines exist, and two endpoints disagreeing about the size of
    the fleet is worse than either being slightly wrong.

    Each row carries `owner_shares_activity`, the owner's opt-in to a live
    activity listing. It is the owner's own setting and not something the
    roster infers, it is off unless they turned it on, and off means a consumer
    must leave that machine out of any "who is sorting right now" view. The
    roster itself still lists every machine, so the counts do not move with the
    opt-in; `/fleet/anon` projects its fields by name, so the opt-in is not in it.
    """
    rows = (
        db.query(Machine, UserIdentity, User.share_activity)
        .outerjoin(
            UserIdentity,
            and_(
                UserIdentity.user_id == Machine.owner_id,
                UserIdentity.provider == "discord",
            ),
        )
        .outerjoin(User, User.id == Machine.owner_id)
        .filter(Machine.archived_at.is_(None))
        .order_by(Machine.created_at)
        .all()
    )
    ids = [machine.id for machine, _, _ in rows]
    lifetime = machine_stats.get_fleet_stats(db)
    recent = _pieces_by_machine_since(db, ids, hours=24)
    this_hour = _pieces_by_machine_since(db, ids, hours=1)
    this_month = _pieces_by_machine_last_days(db, ids, days=30)
    machines = []
    for machine, identity, shares_activity in rows:
        mid = str(machine.id)
        stats_row = lifetime.get(mid, {})
        pieces_seen = int(stats_row.get("pieces_seen") or 0)
        machines.append(
            {
                "id": mid,
                "name": machine.name,
                # NOTE: this is the FLEET-ACTIVE predicate — has this machine
                # sorted enough to be a real one (see ACTIVE_MACHINE_MIN_PIECES)
                # — and NOT the machines table's enabled flag, which used to be
                # served under this name and which no consumer of this endpoint
                # ever read. One endpoint, one meaning of "active".
                "is_active": pieces_seen > ACTIVE_MACHINE_MIN_PIECES,
                "last_seen_at": machine.last_seen_at.isoformat() if machine.last_seen_at else None,
                "created_at": machine.created_at.isoformat(),
                "pieces_seen": pieces_seen,
                "distributed": int(stats_row.get("distributed") or 0),
                "overall_ppm": float(stats_row.get("overall_ppm") or 0.0),
                # Distinct parts and colors this machine has identified, from
                # the same hourly cache as pieces_seen.
                "unique_parts": int(stats_row.get("unique_parts") or 0),
                "unique_colors": int(stats_row.get("unique_colors") or 0),
                "last_24h_pieces": recent.get(mid, 0),
                "last_hour_pieces": this_hour.get(mid, 0),
                "last_30d_pieces": this_month.get(mid, 0),
                # The owner's opt-in to a live activity listing (users.share_activity).
                # Off is the default, and it means "leave this machine out of any
                # live activity listing": a consumer that shows which machines are
                # sorting right now must skip every row where this is false. It is
                # the owner's choice, set on their Hive account settings, and false
                # when the machine has no owner row to ask.
                "owner_shares_activity": bool(shares_activity),
                "owner_discord": None
                if identity is None
                else {
                    "id": identity.provider_user_id,
                    "login": identity.provider_login,
                    "avatar_url": identity.avatar_url,
                },
            }
        )
    active = [m for m in machines if m["is_active"]]
    # Two counts, and a consumer says whichever it means. REGISTERED is the row
    # count and is the wrong number to put in front of people — it counts
    # benches that have never sorted a piece. ACTIVE is the fleet as anybody
    # would describe it out loud. The linked counts are given per population so
    # a ratio is never built out of two different denominators.
    return {
        "machines": machines,
        "active_threshold_pieces": ACTIVE_MACHINE_MIN_PIECES,
        "registered_machine_count": len(machines),
        "active_machine_count": len(active),
        "registered_discord_linked_count": sum(
            1 for m in machines if m["owner_discord"] is not None
        ),
        "active_discord_linked_count": sum(1 for m in active if m["owner_discord"] is not None),
    }


# Domain separator for the machine pseudonym. Machine ids are v4 UUIDs, so the
# hash is not brute-forceable back to one; the separator is belt-and-braces so
# a digest from here can never collide with a digest of the same id computed
# for some other purpose.
_ANON_LABEL_SALT = b"hive/public/fleet-anon/v1"


def _anon_label(machine_id: str) -> str:
    """A stable opaque handle for one machine.

    Stable so a consumer can hold a conversation about the same machine across
    two questions, and opaque so the handle says nothing about whose it is. A
    fresh random label per request would be safer by a hair and useless: the
    thing asking is answering follow-up questions.
    """
    digest = hashlib.sha256(_ANON_LABEL_SALT + machine_id.encode()).hexdigest()
    return "m-" + digest[:6]


@router.get("/fleet/anon", dependencies=[Depends(require_fleet_anon_key)])
def get_public_fleet_anon(db: Session = Depends(get_db)):
    """The roster with every handle back to a person removed.

    For a consumer that REPEATS WHAT IT READS TO STRANGERS. `/fleet` is for one
    that keeps its data as well as it keeps its credential; this is for one that
    by design does not, so the safety has to be in the payload rather than in a
    promise about how the payload gets used.

    What is dropped, and why each one is a handle and not just a nicety:

    * **`owner_discord`** — the obvious one. A named owner is a named person.
    * **`name`** — the owner picked it, and people name a machine after
      themselves, their shop, or their town. It reads like a label and behaves
      like an identifier.
    * **`id`** — the real machine UUID appears in hive URLs and in support
      threads, so it correlates this row with anywhere else it has been seen.
      Replaced by a stable pseudonym, which supports a follow-up question
      without being a join key on anything else.
    * **`last_seen_at`'s time of day** — the non-obvious one, and the reason
      this endpoint exists rather than `/fleet` minus two fields. A timestamp
      per machine, sampled over a fleet, is a daily activity pattern; a daily
      activity pattern is a working-hours schedule; and a schedule is a
      timezone, which is a rough location. Served as a UTC DATE, which still
      answers "has this one run recently" and no longer draws a clock.

    What is kept is what the fleet is: how many machines, how much each has
    sorted, how fast, and whether it is running now — the last as a boolean off
    the trailing-hour count rather than as a time.
    """
    full = _roster(db)
    machines = [
        {
            "label": _anon_label(m["id"]),
            "is_active": m["is_active"],
            "pieces_seen": m["pieces_seen"],
            "distributed": m["distributed"],
            "overall_ppm": m["overall_ppm"],
            "last_24h_pieces": m["last_24h_pieces"],
            "last_30d_pieces": m["last_30d_pieces"],
            # A boolean, not the hour it happened. Same question answered,
            # nothing to plot against a clock.
            "sorting_within_the_hour": m["last_hour_pieces"] > 0,
            "last_seen_date": (m["last_seen_at"] or "")[:10] or None,
            "first_seen_date": (m["created_at"] or "")[:10] or None,
        }
        for m in full["machines"]
    ]
    return {
        "machines": machines,
        "active_threshold_pieces": full["active_threshold_pieces"],
        "active_machine_count": full["active_machine_count"],
        # Deliberately no registered_machine_count: it counts benches that never
        # sorted a piece, and this tier's whole audience is people being told a
        # number out loud. See the note on /fleet.
    }


@router.get("/fleet/detail", dependencies=[Depends(require_fleet_detail_key)])
def get_public_fleet_detail(db: Session = Depends(get_db)):
    """The roster as the operator needs it: every machine with what it runs,
    what it is built from, how it is, and what it sorted day by day.

    Built on `_roster`, so its machines and counts are the roster's exactly;
    each row only gains fields. Those come from tables the workers keep
    (the stats cache, the daily table, the last status report and hardware
    report) and from the profile and upload bookkeeping, all small, so this
    costs about what `/fleet` does. See `services/fleet_detail.py`.
    """
    return fleet_detail.build(db, _roster(db))


@router.get("/fleet/mass", dependencies=[Depends(require_stats_key)])
def get_public_fleet_mass(db: Session = Depends(get_db)):
    """How much the fleet has sorted, by mass rather than by count.

    An aggregate with no machine and no person in it, so it sits in the
    anonymous tier alongside `/stats` — the consumer that draws the headline
    counter is exactly the one that wants this next to it.

    Read `services/fleet_mass.py` before quoting a field: the honest number
    depends on coverage, and the payload carries both a measured sum and an
    extrapolation because neither alone is the answer.

    Served from the worker's last pass, never computed here — the same numbers
    `/stats` carries under `mass`, so the two endpoints cannot disagree. This
    one remains because it is the surface a consumer that wants only weight
    asks, and it costs it nothing to ask.
    """
    return fleet_mass.latest(db)


@router.get("/fleet/reliability", dependencies=[Depends(require_stats_key)])
def get_public_fleet_reliability(db: Session = Depends(get_db)):
    """Fleet runtime, continuous-run durations, anonymized top-cohort averages,
    streaks, and ramp-up speed.

    Anonymous aggregate tier (`stats:read`): contains no machine IDs, names,
    owner handles, or per-machine timestamps. Served straight from the worker's
    published snapshot (`services/fleet_reliability.py`) — the exact same object
    `/stats` carries under `reliability` — and never computed on a request path.
    """
    return fleet_reliability.latest(db)


@router.get("/fleet/records", dependencies=[Depends(require_fleet_key)])
def get_public_fleet_records(db: Session = Depends(get_db)):
    """What a leaderboard needs beyond the roster's counters: each machine's
    speed over the last day and month (and the day's double feeds), which
    machine processed each of the fleet's milestone pieces, the first machine
    to reach each milestone on its own, and the newest parts and colors the
    fleet had never seen before.

    In the identified tier because every answer is keyed by machine id, which
    `/fleet` turns into a name and an owner. Served from the worker's last pass
    and never computed here — see `services/fleet_records.py`, which also says
    why a milestone, once answered, does not change.
    """
    return fleet_records.latest(db)


def _pieces_by_machine_since(db: Session, ids: list, *, hours: int) -> dict[str, int]:
    """Piece count per machine over a trailing window.

    The 24h call uses the same window as the fleet-wide number in /stats, so a
    leaderboard and the headline agree. The 1h call is what tells a consumer a
    machine is actually sorting rather than merely powered on.
    """
    if not ids:
        return {}
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    rows = (
        db.query(MachinePiece.machine_id, func.count())
        .filter(MachinePiece.machine_id.in_(ids))
        .filter(MachinePiece.seen_at >= cutoff)
        .group_by(MachinePiece.machine_id)
        .all()
    )
    return {str(mid): int(n) for mid, n in rows}


def _pieces_by_machine_last_days(db: Session, ids: list, *, days: int) -> dict[str, int]:
    """Piece count per machine over the last ``days`` UTC days, today included.

    The days up to the stats worker's last pass come from machine_daily_stats
    (hourly); only the pieces seen since that pass are counted live, off the
    (machine_id, seen_at) index, so this reads an hour of pieces rather than a
    month. A machine the worker has not seen yet is counted live, whole.
    """
    if not ids:
        return {}
    today = datetime.now(timezone.utc).date()
    first_day = today - timedelta(days=days - 1)
    window_start = datetime(first_day.year, first_day.month, first_day.day, tzinfo=timezone.utc)
    passes = dict(
        db.query(MachineStatsCache.machine_id, MachineStatsCache.computed_at).filter(
            MachineStatsCache.machine_id.in_(ids)
        )
    )
    counts = {
        str(mid): int(n)
        for mid, n in db.query(MachineDailyStats.machine_id, func.sum(MachineDailyStats.pieces_seen))
        .filter(MachineDailyStats.machine_id.in_(list(passes)), MachineDailyStats.day >= first_day)
        .group_by(MachineDailyStats.machine_id)
    }
    since: dict[datetime, list] = {}
    for mid in ids:
        last_pass = passes.get(mid)
        if last_pass is not None and last_pass.tzinfo is None:
            last_pass = last_pass.replace(tzinfo=timezone.utc)
        since.setdefault(max(last_pass or window_start, window_start), []).append(mid)
    for start, mids in since.items():
        for mid, n in (
            db.query(MachinePiece.machine_id, func.count())
            .filter(MachinePiece.machine_id.in_(mids), MachinePiece.seen_at >= start)
            .group_by(MachinePiece.machine_id)
        ):
            counts[str(mid)] = counts.get(str(mid), 0) + int(n)
    return counts


def _rolling_24h_pieces(db: Session, ids: list) -> int:
    """Pieces seen in the trailing 24 hours — a rolling window, not a calendar day.

    Preferred over either day-in-progress number for a live readout: it never
    resets to 0 at a midnight the reader doesn't share, so no zone has to agree
    with any other. Uses the (machine_id, seen_at) index; rows with a NULL
    seen_at drop out of the comparison, same as everywhere else.
    """
    if not ids:
        return 0
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    return int(
        db.query(func.count())
        .select_from(MachinePiece)
        .filter(MachinePiece.machine_id.in_(ids))
        .filter(MachinePiece.seen_at >= cutoff)
        .scalar()
        or 0
    )


def _local_day_in_progress(db: Session, ids: list) -> dict:
    """Day-in-progress and its piece count bucketed in PUBLIC_STATS_LOCAL_TZ.

    Postgres only (prod); the local-zone date math relies on ``timezone()``.
    Elsewhere (SQLite tests) return nothing and the client keeps its UTC fallback.

    The zone conversion happens ONCE, to produce a UTC instant for local
    midnight, and the filter is then a plain range on seen_at. Comparing
    ``date(timezone(tz, seen_at))`` to today instead — which is what this used
    to do — wraps the indexed column in a function, so no index applies and
    every call sequentially scanned the whole table to count one day.
    """
    if db.bind.dialect.name != "postgresql":
        return {}
    today_local, day_start_utc = db.query(
        func.date(func.timezone(PUBLIC_STATS_LOCAL_TZ, func.now())),
        func.timezone(
            PUBLIC_STATS_LOCAL_TZ,
            func.date_trunc("day", func.timezone(PUBLIC_STATS_LOCAL_TZ, func.now())),
        ),
    ).one()
    pieces = (
        db.query(func.count())
        .select_from(MachinePiece)
        .filter(MachinePiece.machine_id.in_(ids))
        .filter(MachinePiece.seen_at >= day_start_utc)
        .scalar()
    ) or 0
    return {"last_day_local": today_local.isoformat(), "last_day_local_pieces": int(pieces)}


# The windows served in one response. A consumer drawing a leaderboard wants
# all of them at once — asking four times for four rankings of the same people
# is four round trips and four chances for them to disagree.
CONTRIBUTOR_PERIODS = ("24h", "7d", "30d", "all")

# How deep each ranking goes. Well past anything a Discord message will show,
# and short enough that four rankings stay one cheap response.
CONTRIBUTOR_LIMIT = 50


@router.get("/contributors", dependencies=[Depends(require_contributors_key)])
def get_public_contributors(db: Session = Depends(get_db)):
    """Who has been labelling, over every window, with Discord where linked.

    WHAT IS DELIBERATELY NOT HERE. No email, obviously. No hive user id: a
    consumer of this needs to rank people and name the ones who opted in, and
    a stable internal identifier for everybody else is a correlation handle it
    has no use for. **And no avatar_url**, which is the non-obvious one — hive
    stores whatever avatar the person's OAuth provider gave, and a Discord
    avatar URL has that person's Discord snowflake embedded in the path.
    Serving it would hand out the Discord id of people who never linked their
    account, which is the exact thing the linkage is supposed to be their
    choice about.

    So an unlinked contributor is a display name and some counts, and nothing
    that reaches back to a person.
    """
    out: dict[str, list[dict]] = {}
    linked: dict[str, dict] = {}
    for period in CONTRIBUTOR_PERIODS:
        rows = leaderboard.get_leaderboard(db, period=period, limit=CONTRIBUTOR_LIMIT)
        ids = [r.user_id for r in rows]
        discord = _discord_by_user(db, ids)
        entries = []
        for r in rows:
            d = discord.get(str(r.user_id))
            if d is not None:
                linked[d["id"]] = d
            entries.append(
                {
                    "display_name": r.display_name,
                    "role": r.role,
                    "total_contributions": r.total_contributions,
                    "total_reviews": r.total_reviews,
                    "piece_color_labels": r.piece_color_labels,
                    "piece_crop_links": r.piece_crop_links,
                    "last_activity_at": r.last_review_at.isoformat() if r.last_review_at else None,
                    "discord": d,
                }
            )
        out[period] = entries
    return {
        "periods": out,
        "limit": CONTRIBUTOR_LIMIT,
        "discord_linked_count": len(linked),
    }


def _discord_by_user(db: Session, user_ids: list) -> dict[str, dict]:
    """The Discord identity for each of these users, where they linked one.

    Same join and the same opt-in rule as the fleet roster: absent means the
    person did not link, not merely that we are not showing it.
    """
    if not user_ids:
        return {}
    rows = (
        db.query(User.id, UserIdentity.provider_user_id, UserIdentity.provider_login)
        .join(
            UserIdentity,
            and_(UserIdentity.user_id == User.id, UserIdentity.provider == "discord"),
        )
        .filter(User.id.in_(user_ids))
        .all()
    )
    return {
        str(uid): {"id": provider_id, "login": login}
        for uid, provider_id, login in rows
    }
