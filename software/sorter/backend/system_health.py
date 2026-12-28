"""How the computer running the Sorter is doing: CPU, memory, temperatures,
disk and the backend process itself.

Read straight from /proc and /sys (Linux; the Orange Pi), so there is no
extra dependency. A sampler thread takes one sample every SAMPLE_INTERVAL_S
and keeps the last HISTORY_SAMPLES, so the page has a history the moment it
opens. Anything a board doesn't have (a thermal zone, cpufreq, the NPU's load
file, which only root can read) is left out rather than reported as zero.
"""

from __future__ import annotations

import os
import re
import shutil
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any, Optional

SAMPLE_INTERVAL_S = 2.0
HISTORY_SAMPLES = 300  # 10 minutes

_NPU_CORE = re.compile(r"Core(\d+):\s*(\d+)%")

# Arm's part numbers (/proc/cpuinfo "CPU part") for the cores these boards use.
_ARM_PARTS = {
    0xD03: "Cortex-A53",
    0xD04: "Cortex-A35",
    0xD05: "Cortex-A55",
    0xD07: "Cortex-A57",
    0xD08: "Cortex-A72",
    0xD09: "Cortex-A73",
    0xD0A: "Cortex-A75",
    0xD0B: "Cortex-A76",
    0xD0D: "Cortex-A77",
    0xD41: "Cortex-A78",
    0xD44: "Cortex-X1",
}


def _read(path: Path) -> Optional[str]:
    try:
        return path.read_text().strip()
    except (OSError, ValueError):
        return None


def _readInt(path: Path) -> Optional[int]:
    text = _read(path)
    try:
        return int(text) if text is not None else None
    except ValueError:
        return None


def _cpuTimes(root: Path) -> dict[str, tuple[int, int]]:
    """(busy, total) jiffies for "cpu" (all cores) and each "cpuN"."""
    out: dict[str, tuple[int, int]] = {}
    text = _read(root / "proc/stat") or ""
    for line in text.splitlines():
        parts = line.split()
        if not parts or not parts[0].startswith("cpu"):
            continue
        values = [int(v) for v in parts[1:9]]
        if len(values) < 4:
            continue
        idle = values[3] + (values[4] if len(values) > 4 else 0)  # idle + iowait
        total = sum(values)
        out[parts[0]] = (total - idle, total)
    return out


def _processTicks(root: Path) -> Optional[int]:
    text = _read(root / "proc/self/stat")
    if not text:
        return None
    # The name in field 2 may hold spaces; the fields after it start at ")".
    fields = text[text.rfind(")") + 2 :].split()
    try:
        return int(fields[11]) + int(fields[12])  # utime + stime
    except (IndexError, ValueError):
        return None


def _percent(now: tuple[int, int], before: Optional[tuple[int, int]]) -> Optional[float]:
    if before is None:
        return None
    busy, total = now[0] - before[0], now[1] - before[1]
    if total <= 0:
        return None
    return round(100.0 * busy / total, 1)


def _memory(root: Path) -> dict[str, Any]:
    info: dict[str, int] = {}
    for line in (_read(root / "proc/meminfo") or "").splitlines():
        key, _, rest = line.partition(":")
        parts = rest.split()
        if parts:
            try:
                info[key] = int(parts[0]) * 1024
            except ValueError:
                pass
    total = info.get("MemTotal")
    available = info.get("MemAvailable")
    out: dict[str, Any] = {"total_bytes": total, "available_bytes": available}
    if total and available is not None:
        out["used_percent"] = round(100.0 * (total - available) / total, 1)
    swap_total = info.get("SwapTotal")
    if swap_total:
        out["swap_total_bytes"] = swap_total
        out["swap_used_bytes"] = swap_total - info.get("SwapFree", 0)
    return out


def _temperatures(root: Path) -> list[dict[str, Any]]:
    zones = []
    for zone in sorted((root / "sys/class/thermal").glob("thermal_zone*"), key=lambda p: int(p.name[12:] or 0)):
        millic = _readInt(zone / "temp")
        if millic is None:
            continue
        name = _read(zone / "type") or zone.name
        zones.append({"name": name.removesuffix("-thermal"), "celsius": round(millic / 1000.0, 1)})
    return zones


def _coreModels(root: Path) -> dict[int, str]:
    """Each core's model, from /proc/cpuinfo; {} where it doesn't say."""
    models: dict[int, str] = {}
    current: Optional[int] = None
    for line in (_read(root / "proc/cpuinfo") or "").splitlines():
        key, _, value = (part.strip() for part in line.partition(":"))
        if key == "processor":
            current = int(value) if value.isdigit() else None
        elif key == "CPU part" and current is not None:
            try:
                models[current] = _ARM_PARTS.get(int(value, 16), f"Arm part {value}")
            except ValueError:
                pass
    return models


def _cores(root: Path) -> list[dict[str, Any]]:
    """Each core's clock, model and kind. On a big.LITTLE board the cores with
    the lowest top speed are "little" (slower, frugal) and the rest "big"
    (fast, for heavy work): an RK3588's big cores come in pairs whose top
    speeds differ from chip to chip (2256 and 2352 MHz, say), and all of them
    are big. With one top speed every core is just a core."""
    models = _coreModels(root)
    cores = []
    base = root / "sys/devices/system/cpu"
    for cpu in sorted(base.glob("cpu[0-9]*"), key=lambda p: int(p.name[3:])):
        freq = cpu / "cpufreq"
        cur = _readInt(freq / "scaling_cur_freq")
        if cur is None:
            continue
        cap = _readInt(freq / "scaling_max_freq")
        hw_max = _readInt(freq / "cpuinfo_max_freq")
        cores.append(
            {
                "name": cpu.name,
                "model": models.get(int(cpu.name[3:])),
                "mhz": round(cur / 1000),
                "max_mhz": round(cap / 1000) if cap else None,
                "hardware_max_mhz": round(hw_max / 1000) if hw_max else None,
            }
        )
    tops = {c["hardware_max_mhz"] for c in cores if c["hardware_max_mhz"]}
    for c in cores:
        c["kind"] = None if len(tops) < 2 else ("little" if c["hardware_max_mhz"] == min(tops) else "big")
    return cores


def _npuLoad(root: Path) -> Optional[list[int]]:
    # Rockchip's NPU driver: "NPU load:  Core0: 12%, Core1:  0%, Core2:  0%,"
    text = _read(root / "sys/kernel/debug/rknpu/load")
    if not text:
        return None
    loads = [int(m.group(2)) for m in _NPU_CORE.finditer(text)]
    return loads or None


def npuCoreChannels() -> dict[int, str]:
    """Which camera channel's model each NPU core runs, from the perception
    code's fixed assignment ({0: "C2", 1: "C3", 2: "C4"}); {} off an RK3588
    build or when it can't be read."""
    try:
        from perception.service import _NPU_CORE_NAMES, _core_for_channel
        from zones.model import CAMERA_ROLE
    except Exception:
        return {}
    out: dict[int, str] = {}
    for channel_id in CAMERA_ROLE:
        try:
            out[_NPU_CORE_NAMES.index(_core_for_channel(channel_id))] = f"C{channel_id}"
        except ValueError:
            continue
    return out


def _disk(path: str) -> Optional[dict[str, Any]]:
    try:
        usage = shutil.disk_usage(path)
    except OSError:
        return None
    return {
        "path": path,
        "total_bytes": usage.total,
        "free_bytes": usage.free,
        "used_percent": round(100.0 * (usage.total - usage.free) / usage.total, 1) if usage.total else None,
    }


def _processMemory(root: Path) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for line in (_read(root / "proc/self/status") or "").splitlines():
        if line.startswith("VmRSS:"):
            out["rss_bytes"] = int(line.split()[1]) * 1024
        elif line.startswith("Threads:"):
            out["threads"] = int(line.split()[1])
    return out


class Sampler:
    def __init__(self, *, root: str = "/", disk_path: str = "/", clock=time.time) -> None:
        self._root = Path(root)
        self._disk_path = disk_path
        self._clock = clock
        self._lock = threading.Lock()
        self._history: deque[dict[str, Any]] = deque(maxlen=HISTORY_SAMPLES)
        self._latest: Optional[dict[str, Any]] = None
        self._last_cpu: dict[str, tuple[int, int]] = {}
        self._last_process: Optional[tuple[int, int]] = None
        self._npu_channels = {str(k): v for k, v in npuCoreChannels().items()}
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def sample(self) -> dict[str, Any]:
        root = self._root
        cpu_now = _cpuTimes(root)
        overall = cpu_now.get("cpu")
        per_core = []
        names = sorted((k for k in cpu_now if k != "cpu"), key=lambda k: int(k[3:]))
        for name in names:
            per_core.append(_percent(cpu_now[name], self._last_cpu.get(name)))
        load = (_read(root / "proc/loadavg") or "").split()
        ticks = _processTicks(root)
        process_cpu = None
        if ticks is not None and overall is not None:
            if self._last_process is not None:
                d_total = overall[1] - self._last_process[1]
                if d_total > 0:
                    # Of one core, the way top shows it: 200% is two cores busy.
                    process_cpu = round(100.0 * (ticks - self._last_process[0]) * max(1, len(names)) / d_total, 1)
            self._last_process = (ticks, overall[1])
        uptime = (_read(root / "proc/uptime") or "").split()
        s: dict[str, Any] = {
            "at": self._clock(),
            "cpu": {
                "percent": _percent(overall, self._last_cpu.get("cpu")) if overall else None,
                "per_core_percent": per_core,
                "load": [float(v) for v in load[:3]] if len(load) >= 3 else None,
                "cores": _cores(root),
            },
            "memory": _memory(root),
            "temperatures": _temperatures(root),
            "npu_percent": _npuLoad(root),
            "npu_channels": self._npu_channels,
            "disk": _disk(self._disk_path),
            "process": {"cpu_percent": process_cpu, "pid": os.getpid(), **_processMemory(root)},
            "uptime_s": float(uptime[0]) if uptime else None,
        }
        self._last_cpu = cpu_now
        with self._lock:
            self._latest = s
            self._history.append(_brief(s))
        return s

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            latest = self._latest
            history = list(self._history)
        if latest is None:
            latest = self.sample()
            history = [_brief(latest)]
        return {"interval_s": SAMPLE_INTERVAL_S, "latest": latest, "history": history}

    def start(self) -> None:
        if self._thread is not None:
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="system-health", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._thread = None

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.sample()
            except Exception:
                pass  # a bad read must never take the sampler down
            self._stop.wait(SAMPLE_INTERVAL_S)


def _brief(s: dict[str, Any]) -> dict[str, Any]:
    """What the history keeps of a sample: the numbers worth a chart."""
    temps = [t["celsius"] for t in s["temperatures"]]
    return {
        "at": s["at"],
        "cpu_percent": s["cpu"]["percent"],
        "memory_percent": s["memory"].get("used_percent"),
        "max_celsius": max(temps) if temps else None,
        "per_core_percent": list(s["cpu"]["per_core_percent"]),
        "celsius": {t["name"]: t["celsius"] for t in s["temperatures"]},
        "npu_percent": list(s["npu_percent"]) if s["npu_percent"] else None,
    }


_sampler: Optional[Sampler] = None


def getSampler() -> Sampler:
    global _sampler
    if _sampler is None:
        _sampler = Sampler()
    return _sampler


# ---------------------------------------------------------------- storage
# What the machine keeps on its card: the database, and each store of files
# beside it against its cap. Asked for once a minute at most: the stores'
# sizes come from database queries, and they change slowly.
STORAGE_TTL_S = 60.0
_storage_lock = threading.Lock()
_storage_cached: Optional[tuple[float, dict[str, Any]]] = None


def _databaseInfo() -> dict[str, Any]:
    import db

    path = db.local_state_db_path()
    out: dict[str, Any] = {"path": str(path)}
    for key, suffix in (("file_bytes", ""), ("wal_bytes", "-wal")):
        try:
            out[key] = (path.parent / (path.name + suffix)).stat().st_size
        except OSError:
            out[key] = 0
    try:
        with db.connect(op="system_health.database") as conn:
            page = int(conn.execute("PRAGMA page_size").fetchone()[0])
            free = int(conn.execute("PRAGMA freelist_count").fetchone()[0])
        # Pages SQLite holds but no longer uses; storage maintenance hands
        # them back to the card a little at a time.
        out["free_bytes"] = page * free
    except Exception:
        out["free_bytes"] = None
    return out


def storage(*, force: bool = False) -> dict[str, Any]:
    global _storage_cached
    with _storage_lock:
        if not force and _storage_cached is not None and time.monotonic() - _storage_cached[0] < STORAGE_TTL_S:
            return _storage_cached[1]
    import db

    database = _databaseInfo()  # before the stores' queries, which may create their tables
    stores: list[dict[str, Any]] = []
    try:
        from server.routers.sharing import _localSummary

        for entry in _localSummary()["local"]:
            stores.append(
                {
                    "key": entry["key"],
                    "label": entry["label"],
                    "count": entry.get("count"),
                    "bytes": entry.get("bytes"),
                    "cap_bytes": entry.get("cap_bytes"),
                }
            )
    except Exception:
        pass  # the database figures still help
    result = {
        "at": time.time(),
        "disk": _disk(str(db.local_state_db_path().parent)),
        "database": database,
        "stores": stores,
    }
    with _storage_lock:
        _storage_cached = (time.monotonic(), result)
    return result


# -------------------------------------------------------------- processes
# What is running and what each takes, like top: CPU as a share of one core
# (so one busy thread reads 100 %), the core it last ran on, and memory. The
# backend's own threads are listed too, by their Python names. Read on
# request: the CPU figures are the change since the previous request, or
# over a short wait when there was none lately.
#
# A process is named by its program and, for an interpreter, its script:
# never the rest of its command line, which can hold a token or a password.
PROCESS_MIN_WINDOW_S = 0.5
PROCESS_MAX_WINDOW_S = 30.0
_INTERPRETERS = re.compile(r"^(python[\d.]*|node|bash|sh|perl|ruby)$")


def _statFields(text: Optional[str]) -> Optional[tuple[str, list[str]]]:
    """(name, the fields after it) from a /proc/<pid>/stat line."""
    if not text:
        return None
    open_, close = text.find("("), text.rfind(")")
    if open_ < 0 or close < 0:
        return None
    return text[open_ + 1 : close], text[close + 2 :].split()


def _command(proc: Path, name: str) -> str:
    raw = (proc / "cmdline").read_bytes() if (proc / "cmdline").exists() else b""
    args = [a.decode(errors="replace") for a in raw.split(b"\0") if a]
    if not args:
        return name  # a kernel thread
    program = os.path.basename(args[0])
    if _INTERPRETERS.match(program):
        for arg in args[1:]:
            if arg in ("-c", "-e"):
                return f"{program} {arg}"  # the rest is code, not a name
            if arg == "-m":
                continue
            if not arg.startswith("-"):
                return f"{program} {os.path.basename(arg)}"
    return program


_users_cached: Optional[tuple[float, dict[int, str]]] = None


def _users() -> dict[int, str]:
    global _users_cached
    if _users_cached is not None and time.monotonic() - _users_cached[0] < 300:
        return _users_cached[1]
    try:
        import pwd

        users = {p.pw_uid: p.pw_name for p in pwd.getpwall()}
    except Exception:
        users = {}
    _users_cached = (time.monotonic(), users)
    return users


class ProcessTable:
    def __init__(
        self,
        *,
        root: str = "/",
        self_pid: Optional[int] = None,
        thread_names=None,
        clock=time.monotonic,
        sleep=time.sleep,
    ) -> None:
        self._root = Path(root)
        self._self_pid = self_pid if self_pid is not None else os.getpid()
        self._thread_names = thread_names or (
            lambda: {t.native_id: t.name for t in threading.enumerate() if t.native_id is not None}
        )
        self._clock = clock
        self._sleep = sleep
        self._lock = threading.Lock()
        self._last: Optional[tuple[float, dict[int, int], dict[int, int]]] = None
        self._tck = os.sysconf("SC_CLK_TCK") if hasattr(os, "sysconf") else 100
        self._page = os.sysconf("SC_PAGE_SIZE") if hasattr(os, "sysconf") else 4096

    def _read(self) -> tuple[list[dict[str, Any]], dict[int, int], list[dict[str, Any]], dict[int, int]]:
        procs: list[dict[str, Any]] = []
        ticks: dict[int, int] = {}
        users = _users()
        for proc in (self._root / "proc").iterdir() if (self._root / "proc").is_dir() else []:
            if not proc.name.isdigit():
                continue
            pid = int(proc.name)
            try:
                parsed = _statFields((proc / "stat").read_text())
                if parsed is None:
                    continue
                name, f = parsed
                ticks[pid] = int(f[11]) + int(f[12])
                uid = None
                for line in (proc / "status").read_text().splitlines():
                    if line.startswith("Uid:"):
                        uid = int(line.split()[1])
                        break
                procs.append(
                    {
                        "pid": pid,
                        "name": name,
                        "command": _command(proc, name),
                        "user": users.get(uid, str(uid)) if uid is not None else None,
                        "state": f[0],
                        "threads": int(f[17]),
                        "core": int(f[36]) if len(f) > 36 else None,
                        "rss_bytes": int(f[21]) * self._page,
                    }
                )
            except (OSError, ValueError, IndexError):
                continue  # gone while being read
        threads: list[dict[str, Any]] = []
        thread_ticks: dict[int, int] = {}
        names = self._thread_names()
        task_dir = self._root / "proc" / str(self._self_pid) / "task"
        for task in task_dir.iterdir() if task_dir.is_dir() else []:
            try:
                parsed = _statFields((task / "stat").read_text())
                if parsed is None:
                    continue
                name, f = parsed
                tid = int(task.name)
                thread_ticks[tid] = int(f[11]) + int(f[12])
                threads.append(
                    {
                        "tid": tid,
                        "name": names.get(tid, name),
                        "state": f[0],
                        "core": int(f[36]) if len(f) > 36 else None,
                    }
                )
            except (OSError, ValueError, IndexError):
                continue
        return procs, ticks, threads, thread_ticks

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            last = self._last
            if last is None or self._clock() - last[0] > PROCESS_MAX_WINDOW_S:
                _, ticks, _, thread_ticks = self._read()
                last = (self._clock(), ticks, thread_ticks)
                self._sleep(PROCESS_MIN_WINDOW_S)
            elif self._clock() - last[0] < PROCESS_MIN_WINDOW_S:
                self._sleep(PROCESS_MIN_WINDOW_S - (self._clock() - last[0]))
            procs, ticks, threads, thread_ticks = self._read()
            now = self._clock()
            window = max(now - last[0], 1e-6)

            def pct(before: dict[int, int], key: int, value: int) -> Optional[float]:
                if key not in before:
                    return None  # started during the window
                return round(100.0 * (value - before[key]) / self._tck / window, 1)

            for p in procs:
                p["cpu_percent"] = pct(last[1], p["pid"], ticks[p["pid"]])
            for t in threads:
                t["cpu_percent"] = pct(last[2], t["tid"], thread_ticks[t["tid"]])
            self._last = (now, ticks, thread_ticks)
        return {
            "at": time.time(),
            "window_s": round(window, 2),
            "memory_total_bytes": _memory(self._root).get("total_bytes"),
            "processes": procs,
            "backend": {"pid": self._self_pid, "threads": threads},
        }


_process_table: Optional[ProcessTable] = None


def getProcessTable() -> ProcessTable:
    global _process_table
    if _process_table is None:
        _process_table = ProcessTable()
    return _process_table
