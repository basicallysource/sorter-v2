"""The Wi-Fi watchdog: where it runs, and how it resets a stuck AP6275P."""

from __future__ import annotations

import json
import subprocess
from typing import Any

import pytest

import wifi_watchdog
from wifi_watchdog import CHIP_RESET, CONFIRM_S, PROBE_S, REASSOCIATE, RETRY_S, WifiWatchdog

CHIP = "/sys/bus/pci/devices/0004:41:00.0"


class FakeMachine(wifi_watchdog.System):
    """An Orange Pi 5 with the AP6275P on wlan0, run as the backend's service,
    reaching the internet over Wi-Fi. `stuck` is the chip's fault; `clears`
    says which step clears it."""

    def __init__(self) -> None:
        self.platform = "linux"
        self.files = {
            "/proc/device-tree/model": "Orange Pi 5",
            f"{CHIP}/vendor": "0x14e4",
            f"{CHIP}/device": "0x449d",
            "/sys/class/net/wlan0/mtu": "1500",
        }
        self.paths = {"/sys/class/net/wlan0/wireless", f"{CHIP}/driver/module"}
        self.links = {f"{CHIP}/driver/module": "/sys/module/bcmdhd"}
        self.dirs = {"/sys/bus/pci/devices": ["0004:40:00.0", "0004:41:00.0"]}
        self.uid = 0
        self.unit: str | None = "sorter-backend.service"
        self.dev = "wlan0"
        self.stuck = False
        self.clears: str | None = REASSOCIATE
        self.gateway_answers_large = True
        self.gateway_answers = True
        self.commands: list[list[str]] = []
        self.clock = 1000.0

    def read(self, path: str) -> str | None:
        return self.files.get(path)

    def exists(self, path: str) -> bool:
        return path in self.paths or path in self.files

    def resolve(self, path: str) -> str:
        return self.links.get(path, path)

    def listdir(self, path: str) -> list[str]:
        return self.dirs.get(path, [])

    def euid(self) -> int:
        return self.uid

    def service(self) -> str | None:
        return self.unit

    def run(self, *command: str, timeout: float = 15.0) -> subprocess.CompletedProcess[str]:
        cmd = list(command)
        self.commands.append(cmd)
        out, rc = "", 0
        if cmd[:3] == ["ip", "-j", "route"]:
            out = json.dumps([{"dst": "1.1.1.1", "gateway": "192.168.1.1", "dev": self.dev}])
        elif cmd[0] == "ping":
            size = int(cmd[cmd.index("-s") + 1])
            large = size > 1000
            ok = self.gateway_answers and not (large and (self.stuck or not self.gateway_answers_large))
            rc = 0 if ok else 1
        elif cmd[:5] == ["nmcli", "-t", "-f", "UUID,DEVICE", "connection"]:
            out = "3f1c-uuid:wlan0\n2b7d-uuid:tailscale0\n"
        elif cmd[:3] == ["nmcli", "connection", "up"] and self.clears == REASSOCIATE:
            self.stuck = False
        elif cmd[:5] == ["ip", "link", "set", "wlan0", "up"] and self.clears == CHIP_RESET:
            self.stuck = False
        return subprocess.CompletedProcess(cmd, rc, stdout=out, stderr="")

    def sleep(self, seconds: float) -> None:
        self.clock += seconds

    def monotonic(self) -> float:
        return self.clock

    def time(self) -> float:
        return 1_765_000_000.0 + self.clock

    def ran(self, *prefix: str) -> int:
        return sum(1 for cmd in self.commands if cmd[: len(prefix)] == list(prefix))


class Store:
    def __init__(self, record: dict[str, Any] | None = None) -> None:
        self.record = record

    def load(self) -> dict[str, Any] | None:
        return self.record

    def save(self, record: dict[str, Any]) -> None:
        self.record = record


def _watchdog(machine: FakeMachine, store: Store | None = None, events: list | None = None) -> WifiWatchdog:
    store = store or Store()
    return WifiWatchdog(
        machine, load=store.load, save=store.save, note=(events.append if events is not None else lambda e: None)
    )


# Where it runs


def test_it_runs_on_an_orange_pi_5_with_the_ap6275p_as_the_backend_service() -> None:
    assert wifi_watchdog.unsupportedReason(FakeMachine()) is None


@pytest.mark.parametrize(
    "change",
    [
        lambda m: setattr(m, "platform", "darwin"),
        lambda m: setattr(m, "platform", "win32"),
        lambda m: m.files.update({"/proc/device-tree/model": "Raspberry Pi 5 Model B Rev 1.0"}),
        lambda m: m.files.pop("/proc/device-tree/model"),
        # Another Wi-Fi chip, or this one on another driver.
        lambda m: m.files.update({f"{CHIP}/device": "0x4433"}),
        lambda m: m.links.update({f"{CHIP}/driver/module": "/sys/module/brcmfmac"}),
        lambda m: m.dirs.update({"/sys/bus/pci/devices": []}),
        # wlan0 is a USB adapter.
        lambda m: (
            m.paths.add("/sys/class/net/wlan0/device/driver"),
            m.paths.add("/sys/class/net/wlan0/device/driver/module"),
            m.links.update({"/sys/class/net/wlan0/device/driver/module": "/sys/module/rtl8xxxu"}),
        ),
        lambda m: m.paths.discard("/sys/class/net/wlan0/wireless"),
        lambda m: setattr(m, "uid", 1000),
        lambda m: setattr(m, "unit", None),
        lambda m: setattr(m, "unit", "user@1000.service"),
    ],
)
def test_anywhere_else_it_does_nothing(change) -> None:
    machine = FakeMachine()
    change(machine)
    assert wifi_watchdog.unsupportedReason(machine)
    assert wifi_watchdog.start(system=machine) is None
    assert machine.commands == []


def test_a_machine_it_does_not_run_on_says_why(monkeypatch) -> None:
    monkeypatch.setattr(wifi_watchdog, "_load", lambda: None)
    machine = FakeMachine()
    machine.platform = "darwin"
    wifi_watchdog.start(system=machine)
    status = wifi_watchdog.status()
    assert status["state"] == "unsupported"
    assert "Orange Pi 5" in status["reason"]


# What it does


def test_over_a_cable_it_only_watches_the_route() -> None:
    machine = FakeMachine()
    machine.dev = "eth0"
    watchdog = _watchdog(machine)
    assert watchdog.tick() == PROBE_S
    assert watchdog.status()["state"] == "idle"
    assert machine.ran("ping") == 0


def test_a_healthy_link_is_left_alone() -> None:
    machine = FakeMachine()
    watchdog = _watchdog(machine)
    for _ in range(5):
        assert watchdog.tick() == PROBE_S
    assert watchdog.status()["state"] == "watching"
    assert machine.ran("nmcli", "connection", "up") == 0
    assert machine.ran("ip", "link") == 0
    # The probe is a full-size packet that may not be fragmented.
    ping = next(cmd for cmd in machine.commands if cmd[0] == "ping")
    assert ping[ping.index("-s") + 1] == "1472" and ping[ping.index("-M") + 1] == "do"


def test_a_stuck_chip_is_cleared_by_reassociating() -> None:
    machine, store, events = FakeMachine(), Store(), []
    watchdog = _watchdog(machine, store, events)
    watchdog.tick()
    machine.stuck = True
    # The first failure is checked again shortly; the second acts.
    assert watchdog.tick() == CONFIRM_S
    assert machine.ran("nmcli", "connection", "up") == 0
    assert watchdog.tick() == PROBE_S
    assert machine.ran("nmcli", "connection", "up", "uuid", "3f1c-uuid") == 1
    assert machine.ran("ip", "link") == 0
    assert not machine.stuck
    status = watchdog.status()
    assert (status["resets"], status["cleared_by_reassociate"], status["cleared_by_chip_reset"]) == (1, 1, 0)
    assert status["last_cleared_by"] == REASSOCIATE
    assert events == [{"cleared_by": REASSOCIATE, "steps": [REASSOCIATE], "seconds": 5.0, "probe_bytes": 1472}]


def test_a_chip_reassociating_does_not_clear_is_restarted() -> None:
    machine, store, events = FakeMachine(), Store(), []
    machine.clears = CHIP_RESET
    watchdog = _watchdog(machine, store, events)
    watchdog.tick()
    machine.stuck = True
    watchdog.tick()
    watchdog.tick()
    downs = [i for i, cmd in enumerate(machine.commands) if cmd == ["ip", "link", "set", "wlan0", "down"]]
    ups = [i for i, cmd in enumerate(machine.commands) if cmd == ["ip", "link", "set", "wlan0", "up"]]
    assert len(downs) == 1 and len(ups) == 1 and downs[0] < ups[0]
    assert not machine.stuck
    assert store.record["link_down"] is False
    status = watchdog.status()
    assert (status["resets"], status["cleared_by_reassociate"], status["cleared_by_chip_reset"]) == (1, 0, 1)
    assert events[0]["steps"] == [REASSOCIATE, CHIP_RESET] and events[0]["cleared_by"] == CHIP_RESET


def test_a_reset_that_does_not_clear_it_is_tried_again_later() -> None:
    machine, store = FakeMachine(), Store()
    machine.clears = None
    watchdog = _watchdog(machine, store)
    watchdog.tick()
    machine.stuck = True
    watchdog.tick()
    watchdog.tick()
    assert watchdog.status()["not_cleared"] == 1
    tried = machine.ran("ip", "link", "set", "wlan0", "down")
    for _ in range(int(RETRY_S // PROBE_S)):
        machine.sleep(watchdog.tick())
    assert machine.ran("ip", "link", "set", "wlan0", "down") == tried
    for _ in range(2):
        machine.sleep(watchdog.tick())
    assert machine.ran("ip", "link", "set", "wlan0", "down") == tried + 1


def test_a_gateway_that_never_answered_a_large_ping_is_not_acted_on() -> None:
    machine = FakeMachine()
    machine.gateway_answers_large = False
    watchdog = _watchdog(machine)
    for _ in range(5):
        watchdog.tick()
    assert machine.ran("nmcli", "connection", "up") == 0
    assert machine.ran("ip", "link") == 0
    assert watchdog.status()["reason"]


def test_a_network_that_answers_nothing_is_left_to_network_manager() -> None:
    machine = FakeMachine()
    watchdog = _watchdog(machine)
    watchdog.tick()
    machine.gateway_answers = False
    for _ in range(5):
        watchdog.tick()
    assert machine.ran("nmcli", "connection", "up") == 0
    assert machine.ran("ip", "link") == 0


def test_the_probe_fits_a_smaller_mtu() -> None:
    machine = FakeMachine()
    machine.files["/sys/class/net/wlan0/mtu"] = "1400"
    _watchdog(machine).tick()
    ping = next(cmd for cmd in machine.commands if cmd[0] == "ping")
    assert ping[ping.index("-s") + 1] == "1372"


def test_a_restart_during_a_chip_reset_brings_wlan0_back_up() -> None:
    machine = FakeMachine()
    store = Store({"resets": 2, "link_down": True})
    _watchdog(machine, store).bringBackUp()
    assert machine.commands == [["ip", "link", "set", "wlan0", "up"]]
    assert store.record == {"resets": 2, "link_down": False}


def test_counts_outlive_a_restart() -> None:
    machine, store = FakeMachine(), Store()
    first = _watchdog(machine, store)
    first.tick()
    machine.stuck = True
    first.tick()
    first.tick()
    machine.clock += 3600
    status = _watchdog(machine, store).status()
    assert status["resets"] == 1
    assert status["last_reset_age_s"] == pytest.approx(3600, abs=60)
