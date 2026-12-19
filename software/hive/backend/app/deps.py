import hashlib
from datetime import datetime, timezone
from uuid import UUID
from typing import Callable, Generator, TypeVar

from fastapi import Cookie, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from app import roles
from app.config import settings
from app.database import STATEMENT_TIMEOUT_KEY, SessionLocal
from app.models.device import Device
from app.models.machine import Machine
from app.models.user import User
from app.models.user_api_key import UserApiKey
from app.services.auth import decode_access_token

API_KEY_PREFIX = "hv_"
API_KEY_SCOPE_MODELS_READ = "models:read"
API_KEY_SCOPE_MODELS_WRITE = "models:write"
API_KEY_SCOPE_SAMPLES_READ = "samples:read"
API_KEY_SCOPE_SAMPLES_WRITE = "samples:write"
API_KEY_SCOPE_KEYS_MANAGE = "keys:manage"
# The two tiers of fleet reporting, and the reason they are two scopes rather
# than one. `stats:read` is the ANONYMOUS tier: fleet-wide aggregates with no
# machine and no person in them, safe for a consumer that is itself public —
# the website widget, anything cached at an edge. `fleet:read` is the
# IDENTIFIED tier: which machines exist, how each is doing, and the owner's
# Discord where that owner linked one. The consumers differ in how well the
# credential is kept (a private box and Spencer's phone, versus a website), so
# the credential has to be able to differ too. One scope for both would mean
# every key that can draw a public counter can also enumerate owners.
API_KEY_SCOPE_STATS_READ = "stats:read"
API_KEY_SCOPE_FLEET_READ = "fleet:read"
# The third tier: who is doing the labelling. Separate from fleet:read because
# it is a different population — machine owners are customers, contributors are
# anyone who has ever reviewed a sample — and a key that should see one has no
# business seeing the other.
API_KEY_SCOPE_CONTRIBUTORS_READ = "contributors:read"
# The DE-IDENTIFIED fleet tier, for a consumer that repeats what it reads to
# strangers. Same machines and the same counts as `fleet:read`, with every
# handle back to a person removed rather than merely omitted from a template:
# no owner identity, no owner-chosen machine name, and a last-seen date instead
# of a timestamp. It is a separate scope and not a flag on `fleet:read` because
# the two differ in who may hold them, and a consumer that should only ever see
# the de-identified view must not hold a credential that can ask for the other.
API_KEY_SCOPE_FLEET_ANON = "fleet:anon"
# The OPERATOR fleet tier: the identified roster plus what running the fleet
# takes — each machine's software, hardware, health, sorting profile, uploads
# and daily history, and the status reports of sorters not linked to a machine.
# Strictly more than `fleet:read`, and a scope of its own for the same reason
# `fleet:anon` is: a consumer drawing a leaderboard of owners has no need for
# what every machine is built from, so its key must not be able to ask. No
# address, hardware serial or contact detail is in it at any tier; see
# `services/fleet_detail.py`.
API_KEY_SCOPE_FLEET_DETAIL = "fleet:detail"
# The parts catalog, split in two because the halves carry different risk.
# `parts:read` is CATALOG FACT — what a part is, what it weighs, how big it is,
# what colors it comes in. `parts:prices` is the market data, which is a
# licensed feed rather than a fact about a brick and is the half worth being
# able to withhold from a consumer that gets the rest. A key that should quote
# a part's weight has no need to quote its price.
API_KEY_SCOPE_PARTS_READ = "parts:read"
API_KEY_SCOPE_PARTS_PRICES = "parts:prices"
# Infrastructure telemetry: storage totals, database size, and the API process's
# own memory counters. Every scope above describes the DATA hive holds; this one
# describes the SERVER holding it, which is a different thing to be trusted with.
# A monitoring key that watches memory over days has no business reading
# machines, parts or contributors, and none of those consumers need to know how
# much disk is left. Admin-only on top of the scope, because the storage and DB
# figures say as much about the business as they do about the box.
API_KEY_SCOPE_SERVER_HEALTH_READ = "server_health:read"
# Sorting profiles and kits, for an assistant a user connects to Hive: read
# them, and write rules, versions and kits. Neither reaches a machine: a
# profile only changes what a machine does when its owner applies it there.
API_KEY_SCOPE_PROFILES_READ = "profiles:read"
API_KEY_SCOPE_PROFILES_WRITE = "profiles:write"
# The pieces the key owner's own machines sorted, so an assistant can build a
# profile from what actually comes through them.
API_KEY_SCOPE_RECORDS_READ = "records:read"
# A later model run's predictions for an owner's machines' pieces, added on
# Hive (the records API). Admin-only: what it writes shows wherever those
# pieces' colours and parts do.
API_KEY_SCOPE_PREDICTIONS_WRITE = "predictions:write"
# Pictures of parts (routers/part_images.py). Read is served on the
# service-to-service surface beside `parts:read`, and is a scope of its own
# because it is a new surface, not a reuse of a neighbour. Write is the bulk
# write of pictures, admin-only.
API_KEY_SCOPE_IMAGES_READ = "images:read"
API_KEY_SCOPE_IMAGES_WRITE = "images:write"
# The scopes any user may put on a key. The rest are for admins: they reach
# fleet-wide or server data.
USER_GRANTABLE_API_KEY_SCOPES = frozenset(
    {API_KEY_SCOPE_PROFILES_READ, API_KEY_SCOPE_PROFILES_WRITE, API_KEY_SCOPE_RECORDS_READ}
)
VALID_API_KEY_SCOPES = frozenset(
    {
        API_KEY_SCOPE_MODELS_READ,
        API_KEY_SCOPE_MODELS_WRITE,
        API_KEY_SCOPE_SAMPLES_READ,
        API_KEY_SCOPE_SAMPLES_WRITE,
        API_KEY_SCOPE_KEYS_MANAGE,
        API_KEY_SCOPE_STATS_READ,
        API_KEY_SCOPE_FLEET_READ,
        API_KEY_SCOPE_FLEET_ANON,
        API_KEY_SCOPE_FLEET_DETAIL,
        API_KEY_SCOPE_CONTRIBUTORS_READ,
        API_KEY_SCOPE_PARTS_READ,
        API_KEY_SCOPE_PARTS_PRICES,
        API_KEY_SCOPE_SERVER_HEALTH_READ,
        API_KEY_SCOPE_PROFILES_READ,
        API_KEY_SCOPE_PROFILES_WRITE,
        API_KEY_SCOPE_RECORDS_READ,
        API_KEY_SCOPE_PREDICTIONS_WRITE,
        API_KEY_SCOPE_IMAGES_READ,
        API_KEY_SCOPE_IMAGES_WRITE,
    }
)


# Paths of machine traffic: the sorters' own API (machine tokens) and the
# hosted services they enroll in (device tokens). Everything else is a person
# or an integration, on the shorter budget.
MACHINE_PATH_PREFIXES = ("/api/machine/", "/api/devices/")

_TIMEOUT_ATTR = "__hive_statement_timeout_ms__"
_Endpoint = TypeVar("_Endpoint", bound=Callable)


def statement_timeout(seconds: float) -> Callable[[_Endpoint], _Endpoint]:
    """Give one endpoint its own statement timeout instead of its path's.

    For the few that legitimately run longer than a request should (an admin
    bulk action over a filter, a cascading delete): put it under the route
    decorator, and say in the endpoint why. Each one is listed in
    agent-docs/process-roles.md. Anything that needs longer than this is a job.
    """

    def mark(endpoint: _Endpoint) -> _Endpoint:
        setattr(endpoint, _TIMEOUT_ATTR, int(seconds * 1000))
        return endpoint

    return mark


def request_statement_timeout_ms(request: Request) -> int | None:
    """How long one SQL statement of this request may run, or None for the
    engine's default (a process that answers no requests)."""
    if not roles.serves_requests():
        return None
    route = request.scope.get("route")
    override = getattr(getattr(route, "endpoint", None), _TIMEOUT_ATTR, None)
    if override is not None:
        return override
    if request.url.path.startswith(MACHINE_PATH_PREFIXES):
        return settings.MACHINE_STATEMENT_TIMEOUT_MS or None
    return settings.REQUEST_STATEMENT_TIMEOUT_MS or None


def get_db(request: Request) -> Generator[Session, None, None]:
    """The request's session. Its statements are bounded
    (``request_statement_timeout_ms``), per transaction: see
    ``app.database.STATEMENT_TIMEOUT_KEY``."""
    db = SessionLocal()
    timeout_ms = request_statement_timeout_ms(request)
    if timeout_ms:
        db.info[STATEMENT_TIMEOUT_KEY] = timeout_ms
        request.state.statement_timeout_ms = timeout_ms
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(default=None),
) -> User:
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_access_token(access_token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    try:
        user_id = UUID(str(payload["sub"]))
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token subject") from None
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    # Stamp explicitly: User instances can be shared across requests via the
    # session identity map, so every auth path must set the credential's
    # machine constraint rather than assume a fresh instance (None = cookie
    # session, unconstrained).
    user._api_key_machine_ids = None
    return user


def get_current_machine(
    db: Session = Depends(get_db),
    authorization: str = Header(...),
) -> Machine:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    raw_token = authorization[7:]
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    machine = db.query(Machine).filter(Machine.token_hash == token_hash, Machine.is_active.is_(True)).first()
    if machine is None:
        raise HTTPException(status_code=401, detail="Invalid machine token")
    return machine


def get_current_device(
    db: Session = Depends(get_db),
    authorization: str = Header(...),
) -> Device:
    """Auth for the hosted-services layer (silently enrolled sorters). Same
    bearer scheme as machines but against the devices table — a machine token
    does not grant device endpoints, and vice versa."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    raw_token = authorization[7:]
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    device = db.query(Device).filter(Device.token_hash == token_hash, Device.is_active.is_(True)).first()
    if device is None:
        raise HTTPException(status_code=401, detail="Invalid device token")
    return device


def require_role(*roles: str):
    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return dependency


def verify_csrf(
    request: Request,
    x_csrf_token: str | None = Header(default=None),
    csrf_token: str | None = Cookie(default=None),
    authorization: str | None = Header(default=None),
) -> None:
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    # Bearer API keys are self-authenticating — CSRF only applies to cookie auth.
    if authorization and authorization.startswith("Bearer "):
        return
    if not x_csrf_token or not csrf_token:
        raise HTTPException(status_code=403, detail="CSRF token missing")
    if x_csrf_token != csrf_token:
        raise HTTPException(status_code=403, detail="CSRF token mismatch")


def normalize_api_key_scopes(scopes: list[str] | None) -> list[str] | None:
    if not scopes:
        return None

    normalized: list[str] = []
    seen: set[str] = set()
    for raw_scope in scopes:
        if not isinstance(raw_scope, str):
            raise HTTPException(status_code=400, detail="API key scopes must be strings")
        scope = raw_scope.strip().lower()
        if not scope:
            continue
        if scope not in VALID_API_KEY_SCOPES:
            raise HTTPException(status_code=400, detail=f"Unknown API key scope: {raw_scope}")
        if scope in seen:
            continue
        seen.add(scope)
        normalized.append(scope)

    return normalized or None


def _parse_key_machine_ids(raw: object) -> frozenset[str] | None:
    """Machine whitelist stored on the key row. None = unconstrained; an empty
    or malformed list collapses to an impossible constraint rather than
    silently widening access."""
    if raw is None:
        return None
    if not isinstance(raw, list):
        return frozenset()
    return frozenset(str(v) for v in raw if isinstance(v, str) and v)


def _resolve_api_key(db: Session, raw_token: str) -> tuple[User, frozenset[str], frozenset[str] | None, UserApiKey]:
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    key = (
        db.query(UserApiKey)
        .filter(UserApiKey.token_hash == token_hash)
        .first()
    )
    if key is None or key.revoked_at is not None:
        raise HTTPException(status_code=401, detail="Invalid or revoked API key")
    expires_at = key.expires_at
    if expires_at is not None:
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= datetime.now(timezone.utc):
            raise HTTPException(status_code=401, detail="API key expired")
    user = db.query(User).filter(User.id == key.user_id, User.is_active.is_(True)).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or revoked API key")
    key.last_used_at = datetime.now(timezone.utc)
    db.add(key)
    db.commit()
    # Deny-by-default: a key grants exactly its stored scopes; a key with no
    # scopes (legacy rows) grants nothing.
    return (
        user,
        frozenset(normalize_api_key_scopes(key.scopes) or []),
        _parse_key_machine_ids(key.machine_ids),
        key,
    )


def get_current_user_or_api_key(
    request: Request,
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(default=None),
    authorization: str | None = Header(default=None),
) -> User:
    """Resolve a user from either the session cookie or an Authorization Bearer `hv_*` API key.

    Machine tokens (raw hex) are rejected here — this dep is for human users only.

    API keys are deny-by-default: any endpoint that accepts them MUST also
    declare its required scopes via ``require_api_key_scopes`` — this dep alone
    only authenticates; without the scope guard a key-authed request will be
    rejected by ``require_api_key_scopes`` elsewhere or silently over-granted
    here, so keep the pair together.
    """
    request.state.auth_via_api_key = False
    request.state.api_key_scopes = frozenset()
    request.state.api_key_id = None

    if authorization and authorization.startswith("Bearer "):
        raw = authorization[7:].strip()
        if raw.startswith(API_KEY_PREFIX):
            user, scopes, machine_ids, key = _resolve_api_key(db, raw)
            request.state.auth_via_api_key = True
            request.state.api_key_scopes = scopes
            request.state.api_key_id = key.id
            # Transient, request-scoped attribute read by the access helpers in
            # services/access_window.py — the credential's machine whitelist
            # rides with the user object so every visibility check sees it.
            user._api_key_machine_ids = machine_ids
            return user
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_access_token(access_token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    try:
        user_id = UUID(str(payload["sub"]))
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token subject") from None
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    user._api_key_machine_ids = None
    return user


def require_role_flex(*roles: str):
    """Like ``require_role`` but accepts either cookie or API-key auth."""

    def dependency(current_user: User = Depends(get_current_user_or_api_key)) -> User:
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user

    return dependency


def require_api_key_scopes(*required_scopes: str):
    normalized_required = tuple(
        scope
        for scope in (normalize_api_key_scopes(list(required_scopes)) or [])
        if isinstance(scope, str)
    )

    def dependency(
        request: Request,
        current_user: User = Depends(get_current_user_or_api_key),
    ) -> User:
        if not getattr(request.state, "auth_via_api_key", False):
            return current_user

        granted_scopes: frozenset[str] = getattr(request.state, "api_key_scopes", frozenset()) or frozenset()
        missing = [scope for scope in normalized_required if scope not in granted_scopes]
        if missing:
            raise HTTPException(
                status_code=403,
                detail=f"API key is missing required scopes: {', '.join(missing)}",
            )
        return current_user

    return dependency


def presented_bearer_key(authorization: str | None, x_stats_key: str | None) -> str:
    """The raw key off a service-to-service request, from either header."""
    presented = x_stats_key
    if not presented and authorization and authorization.startswith("Bearer "):
        presented = authorization[7:]
    return (presented or "").strip()


def resolve_public_scopes(db: Session, presented: str) -> frozenset[str]:
    """Authenticate an `hv_*` key for the service-to-service surface and return
    what it grants.

    The two conditions every tier of that surface shares, checked here so no
    endpoint can forget one: the owner must be an admin, and the key must be
    unconstrained. A machine-scoped key is deliberately *less* powerful than its
    owner (see `services/access_window.py`), and fleet-wide or catalog-wide
    reads are not per-machine data, so there is nothing for the constraint to
    narrow — admitting one would silently hand it everything.

    Raises 401 for anything that is not a well-formed live key.
    """
    if not presented.startswith(API_KEY_PREFIX):
        raise HTTPException(status_code=401, detail="This endpoint requires an API key")
    user, scopes, machine_ids, _key = _resolve_api_key(db, presented)
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    if machine_ids is not None:
        raise HTTPException(
            status_code=403,
            detail="Machine-scoped API keys cannot read fleet-wide or catalog-wide data",
        )
    return scopes


def require_public_scope(scope: str):
    """Dependency: admit a key carrying `scope` on the service-to-service surface.

    Deny-by-default, exactly as `require_api_key_scopes` is for the user-facing
    surface: holding a key is authentication and the scope is the authorization,
    so a new endpoint here means a new scope rather than a reused neighbour.
    """

    def dependency(
        db: Session = Depends(get_db),
        authorization: str | None = Header(default=None),
        x_stats_key: str | None = Header(default=None),
    ) -> None:
        presented = presented_bearer_key(authorization, x_stats_key)
        granted = resolve_public_scopes(db, presented)
        if scope not in granted:
            raise HTTPException(
                status_code=403, detail=f"API key is missing required scopes: {scope}"
            )

    return dependency


def optional_public_scope(scope: str):
    """Dependency: does this already-authenticated request's key carry `scope`?

    For a payload whose SHAPE depends on a second scope — the catalog serves
    market data only to a key that also holds `parts:prices`, and serves the
    same part without it otherwise. Returns a bool rather than raising, so the
    endpoint's own required scope decides admission and this only decides how
    much of the row comes back.
    """

    def dependency(
        db: Session = Depends(get_db),
        authorization: str | None = Header(default=None),
        x_stats_key: str | None = Header(default=None),
    ) -> bool:
        presented = presented_bearer_key(authorization, x_stats_key)
        try:
            return scope in resolve_public_scopes(db, presented)
        except HTTPException:
            return False

    return dependency
