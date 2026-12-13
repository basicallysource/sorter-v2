"""Wi-Fi watchdog: resets the AP6275P Wi-Fi when it stops passing large packets.

The AP6275P Wi-Fi module of the Orange Pi 5 (a Broadcom BCM43752, driver
bcmdhd) can get stuck under steady traffic: small packets still pass, so the
link looks up, but every packet near full size is lost. HTTPS replies are, so
identifications time out, and SSH hangs at key exchange. It stays that way
until the chip is reset or the machine restarts. Reassociating with the access
point clears it about half the time; taking the interface down and up, which
makes the driver power the chip off and load its firmware again, has cleared
it every time seen, in about 12 seconds.

It runs only on that hardware, and only as the backend's own systemd service
running as root: Linux, an Orange Pi 5, a BCM43752 on PCIe bound to bcmdhd,
and wlan0 its interface (unsupportedReason). Anywhere else nothing starts and
nothing on the machine is changed. While it runs, it acts only when the
machine reaches the internet over wlan0, not over a cable.

Every PROBE_S it pings the default gateway with a full-size packet that may
not be fragmented (1,472 bytes of payload at the usual MTU of 1,500). When
that fails while a small ping passes, and again CONFIRM_S later, that is the
fault, and it
  1. reassociates (NetworkManager brings the connection up again), then,
  2. if large pings still fail, takes wlan0 down and up.
A gateway that has not answered a large ping since the watchdog started is
never acted on (some do not answer them at all), nor one that answers no ping
(NetworkManager deals with a lost network). After an attempt that does not
clear it, the next waits RETRY_S.

Each reset is counted (local_state, shown on Settings > Networking), logged,
and kept as a `wifi_reset` fleet telemetry event.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import threading
import time
from typing import Any, Callable

# Its warnings (each reset) reach the service's journal through logging's
# last-resort handler, as fleet_telemetry's do.
log = logging.getLogger(__name__)

IFACE = "wlan0"
# The AP6275P's chip, a Broadcom BCM43752, as it shows on PCIe.
CHIP_VENDOR = "0x14e4"
CHIP_DEVICE = "0x449d"
DRIVER_MODULE = "bcmdhd"
BOARD = "Orange Pi 5"
# The backend's units: sorter-backend.service, sorter-backend-dev.service.
SERVICE_PREFIX = "sorter-backend"

PROBE_S = 60.0
CONFIRM_S = 10.0
RETRY_S = 600.0
# The largest payload one unfragmented packet carries: the MTU less the IPv4
# (20 bytes) and ICMP (8 bytes) headers.
HEADERS_BYTES = 28
MAX_PROBE_BYTES = 1472
SMALL_PROBE_BYTES = 56
REASSOCIATE_WAIT_S = 40.0
LINK_DOWN_S = 3.0
CHIP_RESET_WAIT_S = 20.0
RECONNECT_WAIT_S = 60.0
RECHECK_S = 5.0
# Any address on the internet: which interface the route to it uses.
INTERNET_ADDRESS = "1.1.1.1"

REASSOCIATE = "reassociate"
CHIP_RESET = "chip_reset"
NOT_CLEARED = "not_cleared"


class System:
    """Everything the watchdog reads from or does to the machine."""

    platform = sys.platform

    def read(self, path: str) -> str | None:
        try:
            with open(path, "rb") as handle:
                return handle.read().decode(errors="replace").replace("\0", "").strip()
        except OSError:
            return None

    def exists(self, path: str) -> bool:
        return os.path.exists(path)

    def resolve(self, path: str) -> str:
        return os.path.realpath(path)

    def listdir(self, path: str) -> list[str]:
        try:
            return sorted(os.listdir(path))
        except OSError:
            return []

    def euid(self) -> int:
        return os.geteuid() if hasattr(os, "geteuid") else -1

    def service(self) -> str | None:
        from environment_sync import ownService

        return ownService()

    def run(self, *command: str, timeout: float = 15.0) -> subprocess.CompletedProcess[str] | None:
        try:
            return subprocess.run(
                list(command), capture_output=True, text=True, timeout=timeout, check=False,
                env={**os.environ, "LC_ALL": "C"},
            )
        except (OSError, subprocess.SubprocessError):
            return None

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

    def monotonic(self) -> float:
        return time.monotonic()

    def time(self) -> float:
        return time.time()


def unsupportedReason(system: System) -> str | None:
    """Why the watchdog does not run on this machine, or None when it does."""
    if not system.platform.startswith("linux"):
        return "Only for an Orange Pi 5 running Linux."
    model = system.read("/proc/device-tree/model") or ""
    if not model.startswith(BOARD):
        return "Only for an Orange Pi 5."
    if not _chipOnBcmdhd(system):
        return "Only for the AP6275P Wi-Fi module (BCM43752, driver bcmdhd)."
    net = f"/sys/class/net/{IFACE}"
    if not system.exists(f"{net}/wireless") and not system.exists(f"{net}/phy80211"):
        return f"The AP6275P is not {IFACE}."
    # bcmdhd's interfaces have no device of their own in sysfs; one that has is
    # another adapter (a USB one) under that name.
    if system.exists(f"{net}/device/driver") and _module(system, f"{net}/device/driver") != DRIVER_MODULE:
        return f"{IFACE} is another adapter."
    if system.euid() != 0:
        return "Only when the sorter software runs as root."
    service = system.service()
    if not service or not service.startswith(SERVICE_PREFIX):
        return "Only when the sorter software runs as its system service."
    return None


def _chipOnBcmdhd(system: System) -> bool:
    root = "/sys/bus/pci/devices"
    for name in system.listdir(root):
        device = f"{root}/{name}"
        if (
            system.read(f"{device}/vendor") == CHIP_VENDOR
            and system.read(f"{device}/device") == CHIP_DEVICE
            and _module(system, f"{device}/driver") == DRIVER_MODULE
        ):
            return True
    return False


def _module(system: System, driver_path: str) -> str | None:
    if not system.exists(f"{driver_path}/module"):
        return None
    return os.path.basename(system.resolve(f"{driver_path}/module"))


class WifiWatchdog:
    def __init__(
        self,
        system: System,
        *,
        load: Callable[[], dict[str, Any] | None],
        save: Callable[[dict[str, Any]], None],
        note: Callable[[dict[str, Any]], None] = lambda event: None,
    ) -> None:
        self._system = system
        self._load = load
        self._save = save
        self._note = note
        self._lock = threading.Lock()
        self._state = "idle"
        self._reason: str | None = "Starting."
        self._gateway: str | None = None
        self._probe_bytes: int | None = None
        # Gateways that answered a large ping since the watchdog started.
        self._answered: set[str] = set()
        self._fails = 0
        self._retry_at = 0.0

    def start(self) -> None:
        threading.Thread(target=self._loop, daemon=True, name="wifi-watchdog").start()

    def _loop(self) -> None:
        try:
            self.bringBackUp()
        except Exception as exc:
            log.warning("wifi watchdog: %s", exc)
        while True:
            try:
                wait = self.tick()
            except Exception as exc:
                log.warning("wifi watchdog: %s", exc)
                wait = PROBE_S
            self._system.sleep(wait)

    def bringBackUp(self) -> None:
        """A restart while wlan0 was down for a chip reset left it down: bring
        it up."""
        if not (self._load() or {}).get("link_down"):
            return
        log.warning("wifi watchdog: %s was left down by a reset; bringing it up", IFACE)
        self._system.run("ip", "link", "set", IFACE, "up")
        self._record(link_down=False)

    def tick(self) -> float:
        """One check; returns how long to wait before the next."""
        gateway = self._wifiGateway()
        if gateway is None:
            self._set("idle", "Not reaching the internet over Wi-Fi.", None)
            self._fails = 0
            return PROBE_S
        size = self._probeBytes()
        self._probe_bytes = size
        if self._ping(gateway, size):
            self._answered.add(gateway)
            self._fails = 0
            self._set("watching", None, gateway)
            return PROBE_S
        if gateway not in self._answered:
            self._set("watching", "Waiting for the router to answer a full-size ping.", gateway)
            return PROBE_S
        self._set("watching", None, gateway)
        if not self._ping(gateway, SMALL_PROBE_BYTES):
            # Nothing gets through: the network is gone, which NetworkManager
            # deals with.
            self._fails = 0
            return PROBE_S
        if self._system.monotonic() < self._retry_at:
            return PROBE_S
        self._fails += 1
        if self._fails < 2:
            return CONFIRM_S
        self._fails = 0
        self._reset(gateway, size)
        return PROBE_S

    def _reset(self, gateway: str, size: int) -> None:
        started = self._system.monotonic()
        wall = self._system.time()
        self._set("resetting", None, gateway)
        log.warning(
            "wifi watchdog: %d-byte pings to %s fail while small ones pass: the Wi-Fi is stuck; resetting it",
            size, gateway,
        )
        connection = self._activeConnection()
        steps: list[str] = []
        cleared_by: str | None = None
        if connection:
            steps.append(REASSOCIATE)
            log.warning("wifi watchdog: reassociating")
            self._system.run("nmcli", "connection", "up", "uuid", connection, timeout=60.0)
            if self._recovered(REASSOCIATE_WAIT_S):
                cleared_by = REASSOCIATE
        if cleared_by is None:
            steps.append(CHIP_RESET)
            log.warning("wifi watchdog: taking %s down and up (the chip restarts)", IFACE)
            self._record(link_down=True)
            self._system.run("ip", "link", "set", IFACE, "down")
            self._system.sleep(LINK_DOWN_S)
            self._system.run("ip", "link", "set", IFACE, "up")
            self._record(link_down=False)
            if self._recovered(CHIP_RESET_WAIT_S):
                cleared_by = CHIP_RESET
            elif connection:
                self._system.run("nmcli", "connection", "up", "uuid", connection, timeout=60.0)
                if self._recovered(RECONNECT_WAIT_S):
                    cleared_by = CHIP_RESET
        seconds = round(self._system.monotonic() - started, 1)
        if cleared_by is None:
            self._retry_at = self._system.monotonic() + RETRY_S
            log.warning("wifi watchdog: still stuck after %s s; trying again in %d min", seconds, RETRY_S // 60)
        else:
            log.warning("wifi watchdog: cleared by %s in %s s", cleared_by.replace("_", " "), seconds)
        counts = self._load() or {}
        outcome = cleared_by or NOT_CLEARED
        self._record(
            resets=int(counts.get("resets") or 0) + 1,
            **{outcome: int(counts.get(outcome) or 0) + 1},
            last={"at": wall, "cleared_by": cleared_by, "seconds": seconds},
        )
        self._note({"cleared_by": cleared_by, "steps": steps, "seconds": seconds, "probe_bytes": size})
        self._set("watching", None, gateway)

    def _recovered(self, within_s: float) -> bool:
        deadline = self._system.monotonic() + within_s
        while self._system.monotonic() < deadline:
            self._system.sleep(RECHECK_S)
            gateway = self._wifiGateway()
            if gateway is not None and self._ping(gateway, self._probeBytes()):
                return True
        return False

    def _wifiGateway(self) -> str | None:
        """The gateway, when the route to the internet goes out wlan0."""
        result = self._system.run("ip", "-j", "route", "get", INTERNET_ADDRESS, timeout=5.0)
        try:
            routes = json.loads(result.stdout) if result is not None and result.returncode == 0 else []
        except ValueError:
            return None
        route = routes[0] if isinstance(routes, list) and routes and isinstance(routes[0], dict) else {}
        gateway = route.get("gateway")
        if route.get("dev") != IFACE or not isinstance(gateway, str) or not gateway:
            return None
        return gateway

    def _probeBytes(self) -> int:
        try:
            mtu = int(self._system.read(f"/sys/class/net/{IFACE}/mtu") or "")
        except ValueError:
            return MAX_PROBE_BYTES
        return max(SMALL_PROBE_BYTES, min(MAX_PROBE_BYTES, mtu - HEADERS_BYTES))

    def _ping(self, gateway: str, size: int) -> bool:
        result = self._system.run(
            "ping", "-q", "-n", "-c", "3", "-W", "2", "-M", "do", "-s", str(size), "-I", IFACE, gateway,
            timeout=15.0,
        )
        return result is not None and result.returncode == 0

    def _activeConnection(self) -> str | None:
        result = self._system.run("nmcli", "-t", "-f", "UUID,DEVICE", "connection", "show", "--active", timeout=10.0)
        for line in (result.stdout if result is not None and result.returncode == 0 else "").splitlines():
            uuid, _, device = line.partition(":")
            if device == IFACE and uuid:
                return uuid
        return None

    def _record(self, **values: Any) -> None:
        with self._lock:
            self._save({**(self._load() or {}), **values})

    def _set(self, state: str, reason: str | None, gateway: str | None) -> None:
        with self._lock:
            self._state, self._reason, self._gateway = state, reason, gateway

    def status(self) -> dict[str, Any]:
        with self._lock:
            live = {"state": self._state, "reason": self._reason, "gateway": self._gateway,
                    "probe_bytes": self._probe_bytes}
        return {**live, **_counts(self._load(), self._system.time())}


def _counts(record: dict[str, Any] | None, now: float) -> dict[str, Any]:
    record = record or {}
    last = record.get("last") if isinstance(record.get("last"), dict) else {}
    at = last.get("at")
    return {
        "resets": int(record.get("resets") or 0),
        "cleared_by_reassociate": int(record.get(REASSOCIATE) or 0),
        "cleared_by_chip_reset": int(record.get(CHIP_RESET) or 0),
        "not_cleared": int(record.get(NOT_CLEARED) or 0),
        "last_reset_age_s": round(max(0.0, now - at), 1) if isinstance(at, (int, float)) else None,
        "last_cleared_by": last.get("cleared_by"),
    }


_service: WifiWatchdog | None = None
_unsupported: str | None = None


def _load() -> dict[str, Any] | None:
    import local_state

    return local_state.getWifiWatchdog()


def _save(record: dict[str, Any]) -> None:
    import local_state

    local_state.setWifiWatchdog(record)


def start(sorting: Callable[[], bool] = lambda: False, system: System | None = None) -> WifiWatchdog | None:
    """Start watching when this machine is one it is for; else do nothing."""
    global _service, _unsupported
    system = system or System()
    _unsupported = unsupportedReason(system)
    if _unsupported is not None:
        print(f"[startup] wifi watchdog: off. {_unsupported}", file=sys.stderr, flush=True)
        return None

    def note(event: dict[str, Any]) -> None:
        import telemetry_store

        try:
            telemetry_store.write(
                "wifi_reset", telemetry_store.FORM_EVENT, {**event, "sorting": bool(sorting())},
                started_at=system.time(),
            )
        except Exception as exc:
            log.warning("wifi watchdog: reset not kept for telemetry: %s", exc)

    _service = WifiWatchdog(system, load=_load, save=_save, note=note)
    _service.start()
    print(f"[startup] wifi watchdog: on, watching {IFACE}", file=sys.stderr, flush=True)
    return _service


def status() -> dict[str, Any]:
    """What the watchdog is doing, and the resets it has made, for the Wi-Fi
    section of Settings > Networking."""
    if _service is not None:
        return _service.status()
    reason = _unsupported or "Not started."
    try:
        record = _load()
    except Exception:
        record = None
    return {"state": "unsupported", "reason": reason, "gateway": None, "probe_bytes": None,
            **_counts(record, time.time())}
