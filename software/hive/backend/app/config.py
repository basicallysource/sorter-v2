import base64
import secrets
from pathlib import Path
from typing import Callable, Literal

from cryptography.fernet import Fernet
from pydantic_settings import BaseSettings

_INSECURE_SECRET_VALUES = frozenset({"", "change-me-in-production"})


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    # Which part of Hive this process is (agent-docs/process-roles.md):
    #   all    everything in one process: requests and every background worker.
    #          The default, so a dev server and the tests need nothing else.
    #   web    answers requests and starts no background work at all.
    #   worker the background workers and nothing else (`python -m app.worker`).
    # Production runs one `web` and one `worker` from the same image, so a slow
    # pass over the fleet can never take the interpreter from a request.
    HIVE_ROLE: Literal["all", "web", "worker"] = "all"
    # How long one SQL statement of a request may run before Postgres cancels
    # it, set per transaction (SET LOCAL) in every process that answers
    # requests. A page fails in seconds instead of holding a connection for a
    # minute; anything that needs longer is a job. Machine traffic
    # (/api/machine/..., /api/devices/...) has its own budget. An endpoint that
    # legitimately runs longer says so with `@statement_timeout(...)` (app.deps).
    # 0 turns it off. The engine's own 60 s (database.py) still applies to
    # everything else: workers, startup, scripts.
    REQUEST_STATEMENT_TIMEOUT_MS: int = 15_000
    MACHINE_STATEMENT_TIMEOUT_MS: int = 20_000
    # The worker process reports its workers' state to the database this often
    # (what the web process shows on the admin pages) and touches
    # WORKER_HEARTBEAT_FILE after each report, which is its container's
    # healthcheck. It looks for requests from the web process (run a pass now,
    # start a catalog sync) every WORKER_POLL_INTERVAL_S.
    WORKER_HEARTBEAT_INTERVAL_S: float = 15.0
    WORKER_POLL_INTERVAL_S: float = 2.0
    WORKER_HEARTBEAT_FILE: str = "/tmp/hive-worker-heartbeat"
    DATABASE_URL: str = "postgresql://hive:hive_dev@localhost:5432/hive"
    JWT_SECRET: str | None = None
    UPLOAD_DIR: str = "data/uploads"
    # Local dir scanned for color-classifier models (`.onnx`). One row per file is
    # reconciled into the color_models table; the active one serves piece-color
    # predictions. Model bytes are uploaded here out of band (not through the API).
    COLOR_MODEL_DIR: str = "data/color_models"
    # Local dir scanned for piece_link matcher models. Each model is a pair of
    # ONNX graphs (`*.encoder.onnx` + `*.head.onnx`, grouped by their baked
    # `hive.name`); one row per pair is reconciled into the link_models table.
    # The active one scores "same physical piece" upstream crops in the labeling
    # view in place of the time/angle heuristic. Uploaded here out of band.
    LINK_MODEL_DIR: str = "data/link_models"
    STORAGE_BACKEND: str = "local"
    S3_BUCKET: str = ""
    S3_ENDPOINT_URL: str = ""
    S3_REGION: str = ""
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""
    S3_SERVE_MODE: str = "redirect"
    S3_PRESIGNED_EXPIRY_SECONDS: int = 3600
    CORS_ORIGIN: str = "http://localhost:5174"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    # Reviews required before a sample can flip out of 'in_review' into a
    # final status. Aligned with REVIEW_CONSENSUS_TARGET so the global status
    # only resolves once the queue stops serving the sample — no "tentative
    # accepted after the first vote" race. Unanimity is enforced by
    # recompute_sample_status: 3✓ → accepted, 3✗ → rejected, any mix → conflict.
    MIN_REVIEWS_FOR_CONSENSUS: int = 3
    # Once a sample has REVIEW_CONSENSUS_TARGET independent reviews, it drops
    # out of every reviewer's queue regardless of whether they personally
    # reviewed it. Edge cases (ties / conflicts) can be revisited via the
    # samples list; the queue is for fresh work.
    REVIEW_CONSENSUS_TARGET: int = 3
    COOKIE_SECURE: bool = False
    APP_BASE_URL: str | None = None
    GITHUB_CLIENT_ID: str | None = None
    GITHUB_CLIENT_SECRET: str | None = None
    GITHUB_REDIRECT_URI: str | None = None
    GITHUB_OAUTH_STATE_EXPIRE_MINUTES: int = 10
    DISCORD_CLIENT_ID: str | None = None
    DISCORD_CLIENT_SECRET: str | None = None
    DISCORD_REDIRECT_URI: str | None = None
    BLA_API_KEY: str = ""
    SORTING_PROFILE_PARTS_DB_PATH: str = "data/profile_builder/parts.db"
    SORTING_PROFILE_BRICKSTORE_DB_PATH: str = "~/Library/Caches/BrickStore/database-v12"
    SORTING_PROFILE_LDRAW_LIBRARY_DIR: str = "ldraw_lib"
    PROFILE_CATALOG_AUTO_SYNC_ENABLED: bool = True
    PROFILE_CATALOG_AUTO_SYNC_CHECK_INTERVAL_MINUTES: int = 60
    PROFILE_CATALOG_AUTO_SYNC_SETS_MAX_AGE_HOURS: int = 24
    PROFILE_CATALOG_AUTO_SYNC_PARTS_MAX_AGE_HOURS: int = 24
    PROFILE_CATALOG_AUTO_SYNC_COLORS_MAX_AGE_HOURS: int = 24
    PROFILE_CATALOG_AUTO_SYNC_CATEGORIES_MAX_AGE_HOURS: int = 168
    # The worker process never loads the parts catalog; a sync or the default
    # profiles run in a child process (app.services.catalog_tasks), one at a
    # time, stopped after this long. A sync cut short runs again at the next
    # auto-sync check.
    CATALOG_TASK_TIMEOUT_MINUTES: float = 120
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    # Perceptron exposes an OpenAI-compatible /v1/chat/completions endpoint.
    PERCEPTRON_BASE_URL: str = "https://api.perceptron.inc/v1"
    # Hard cap on in-flight teacher items across all providers combined. Per-provider
    # concurrency is also capped (see adapter.max_concurrent) so a single noisy provider
    # can't starve the pool — this is just the upper bound on overall thread count.
    TEACHER_WORKER_PARALLELISM: int = 8
    # Background condition-sample auto-labeler. Off by default — operators
    # opt in by setting a Perceptron key + flipping the flag.
    CONDITION_WORKER_ENABLED: bool = False
    CONDITION_WORKER_PERCEPTRON_API_KEY: str | None = None
    CONDITION_WORKER_POLL_INTERVAL_S: float = 5.0
    CONDITION_WORKER_BATCH_SIZE: int = 5
    CONDITION_WORKER_MIN_INTERVAL_S: float = 0.20
    # How often the background worker brings per-machine dashboard stats
    # (machine_stats_cache, the daily table, the per-day piece keys the fleet
    # mass and records read) up to date. A pass reads only the machine-days
    # whose pieces changed (services/piece_days.py), a few seconds, so it runs
    # often. Clamped to a 60s floor in the worker.
    MACHINE_STATS_REFRESH_INTERVAL_MINUTES: int = 10
    # How often the background worker walks the object store for the admin
    # server-health page (server_storage_cache). The walk lists every S3 key (over
    # an hour at ~12M objects), so once a day is plenty for a number on an
    # admin page. Clamped to a 5min floor in the worker.
    SERVER_STORAGE_REFRESH_INTERVAL_MINUTES: int = 1440
    # How often the background worker recomputes what the fleet has sorted by
    # weight: the per-machine part counts the stats worker keeps plus a catalog
    # lookup, on a clock and never on a request. A lifetime total half an hour
    # stale differs from a live one in a digit nobody reads. 60s floor.
    FLEET_MASS_REFRESH_INTERVAL_MINUTES: int = 30
    # How often the fleet records are recomputed: per-machine speed, who reached
    # each milestone first, the newest parts and colors found. Reads what the
    # stats worker keeps and a day of pieces, on a clock and never a request.
    # 60s floor.
    FLEET_RECORDS_REFRESH_INTERVAL_MINUTES: int = 15
    # How often the anonymized fleet reliability & continuous-run summary is
    # recomputed (services/fleet_reliability.py). Folds machine_daily_stats and
    # incrementally updates only changed machine-days in the 30-day window.
    # 60s floor.
    FLEET_RELIABILITY_REFRESH_INTERVAL_MINUTES: int = 30
    # Short single-flight in-process TTL cache for GET /api/public/stats so
    # bursts or overlapping polls never recompute the cached fold concurrently.
    # Set to 0 to disable (tests).
    PUBLIC_STATS_CACHE_TTL_SECONDS: float = 15.0
    # The general job queue (app.services.job_queue): rows in `jobs`, run by
    # worker threads in the process that runs background work (HIVE_ROLE
    # worker or all; a web process never runs jobs, whatever this says). Off
    # by default: jobs can still be queued while it is off, and they wait until
    # a process with it on picks them up.
    JOB_WORKER_ENABLED: bool = False
    # Worker threads. One keeps background work to at most one core of the
    # box, whatever is queued.
    JOB_WORKER_CONCURRENCY: int = 1
    # How long an idle worker waits before looking for due jobs again (it is
    # also woken at once when this process queues one).
    JOB_WORKER_POLL_INTERVAL_S: float = 5.0
    # Rest after each job, so a long backlog never keeps a core busy back to
    # back and the API always gets a turn.
    JOB_WORKER_PAUSE_S: float = 0.5
    # Nice value for the worker threads on Linux (per thread there): 0 leaves
    # them at the API's priority, higher lets every request go first.
    JOB_WORKER_NICE: int = 10
    # How long finished jobs are kept before the worker deletes them.
    JOB_KEEP_DONE_HOURS: float = 72.0
    JOB_KEEP_FAILED_DAYS: float = 30.0
    # Local dir scanned for colour-reference palette finders (`.onnx` with
    # hive.kind = swatch_finder). One row per file is reconciled into the
    # swatch_models table; while one is active, every classification-camera
    # sample gets a swatch_find job. Uploaded here out of band.
    SWATCH_MODEL_DIR: str = "data/swatch_models"
    # The sample source roles that are the classification camera's raw frames.
    SWATCH_FIND_SOURCE_ROLES: tuple[str, ...] = ("classification_channel",)
    # onnxruntime threads for one swatch_find pass (a 3840x2160 frame runs
    # its network at 960x544).
    SWATCH_FINDER_THREADS: int = 1
    # Newest full-size GLM as of 2026-09: ~$1.4/M in, ~$4.4/M out, roughly half
    # of Sonnet 5 on the blended cost factor. The settings page reads this from
    # GET /api/ai/models rather than hardcoding it.
    DEFAULT_AI_MODEL: str = "z-ai/glm-5.3"
    PROFILE_AI_PROMPT_CACHE_ENABLED: bool = True
    PROFILE_AI_PROMPT_CACHE_TTL: str | None = None
    SECRET_ENCRYPTION_KEY: str | None = None
    DEV_SECRET_DIR: str = "data/dev-secrets"
    # Shared secret for the service-to-service aggregate-stats API
    # (app.routers.public_stats). A caller presenting this key gets the same
    # aggregate analytics an admin sees on the all-machines page. Empty disables
    # the endpoint (503).
    PUBLIC_STATS_API_KEY: str = ""
    # Where operator alerts go (app/services/admin_alert.py): the whole URL of
    # a notification endpoint and its bearer token. Either empty: alerts are
    # only logged.
    ADMIN_ALERT_URL: str = ""
    ADMIN_ALERT_TOKEN: str = ""
    # The stats worker alerts the operator (once a day) while the server's disk,
    # which the database lives on, has less than this share of it free. The
    # database grows every day; a full disk stops it. Above the room the
    # nightly dump needs, so the alert comes before the dump is refused.
    DISK_ALERT_FREE_PCT: float = 15.0
    # Turning sorters' file uploads away while this process is overloaded
    # (app/middleware/load_shed.py): too many uploads or requests in flight,
    # or the container's memory past this fraction of its limit (0 turns the
    # memory check off). A refusal is a 429 with this Retry-After; refusals
    # continue until LOAD_SHED_HOLD_S passes with nothing tripping.
    LOAD_SHED_MAX_UPLOADS_IN_FLIGHT: int = 16
    LOAD_SHED_MAX_REQUESTS_IN_FLIGHT: int = 80
    LOAD_SHED_MEMORY_FRACTION: float = 0.8
    LOAD_SHED_HOLD_S: float = 60.0
    LOAD_SHED_RETRY_AFTER_S: int = 60
    MAX_MODEL_FILE_SIZE: int = 2 * 1024 * 1024 * 1024
    ALLOWED_MODEL_RUNTIMES: tuple[str, ...] = ("onnx", "ncnn", "hailo", "pytorch", "rknn")

    @property
    def public_app_url(self) -> str:
        return (self.APP_BASE_URL or self.CORS_ORIGIN).rstrip("/")

    @property
    def github_redirect_uri(self) -> str:
        if self.GITHUB_REDIRECT_URI:
            return self.GITHUB_REDIRECT_URI
        return f"{self.public_app_url}/api/auth/github/callback"

    @property
    def github_oauth_enabled(self) -> bool:
        return bool(self.GITHUB_CLIENT_ID and self.GITHUB_CLIENT_SECRET)

    @property
    def discord_redirect_uri(self) -> str:
        if self.DISCORD_REDIRECT_URI:
            return self.DISCORD_REDIRECT_URI
        return f"{self.public_app_url}/api/auth/discord/callback"

    @property
    def discord_oauth_enabled(self) -> bool:
        return bool(self.DISCORD_CLIENT_ID and self.DISCORD_CLIENT_SECRET)

    @property
    def environment(self) -> str:
        normalized = (self.ENVIRONMENT or "").strip().lower()
        return normalized or "development"

    @property
    def is_development(self) -> bool:
        return self.environment in {"development", "dev", "local", "test"}

    @property
    def jwt_signing_key(self) -> str:
        candidate = (self.JWT_SECRET or "").strip()
        if self._is_secure_secret(candidate):
            if not self.is_development and len(candidate) < 32:
                raise RuntimeError("JWT_SECRET must be at least 32 characters outside development.")
            return candidate
        if not self.is_development:
            raise RuntimeError("JWT_SECRET must be set to a strong random value outside development.")
        return self._get_or_create_dev_secret("jwt_secret.txt", lambda: secrets.token_urlsafe(64))

    @property
    def secret_encryption_key(self) -> str:
        candidate = (self.SECRET_ENCRYPTION_KEY or "").strip()
        if self._is_secure_secret(candidate):
            self._validate_fernet_key(candidate)
            return candidate
        if not self.is_development:
            raise RuntimeError("SECRET_ENCRYPTION_KEY must be set to a valid Fernet key outside development.")
        return self._get_or_create_dev_secret(
            "secret_encryption.key",
            lambda: base64.urlsafe_b64encode(secrets.token_bytes(32)).decode(),
        )

    def validate_security_configuration(self) -> None:
        _ = self.jwt_signing_key
        _ = self.secret_encryption_key

    @staticmethod
    def _is_secure_secret(value: str) -> bool:
        return value not in _INSECURE_SECRET_VALUES

    @staticmethod
    def _validate_fernet_key(value: str) -> None:
        try:
            Fernet(value.encode())
        except Exception as exc:  # pragma: no cover - cryptography owns validation details
            raise RuntimeError("SECRET_ENCRYPTION_KEY must be a valid Fernet key.") from exc

    def _get_or_create_dev_secret(self, file_name: str, generate: Callable[[], str]) -> str:
        secret_dir = self._resolve_dev_secret_dir()
        secret_dir.mkdir(parents=True, exist_ok=True)
        secret_path = secret_dir / file_name
        if secret_path.exists():
            existing = secret_path.read_text().strip()
            if existing:
                return existing

        value = generate()
        secret_path.write_text(value)
        try:
            secret_path.chmod(0o600)
        except OSError:
            pass
        return value

    def _resolve_dev_secret_dir(self) -> Path:
        candidate = Path(self.DEV_SECRET_DIR).expanduser()
        if candidate.is_absolute():
            return candidate
        return Path(__file__).resolve().parents[1] / candidate

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
settings.validate_security_configuration()
