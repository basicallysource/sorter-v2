from pathlib import Path

import system_health


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def _stat(root: Path, all_busy: int, all_idle: int, core_busy: list[int], core_idle: list[int], ticks: int) -> None:
    lines = [f"cpu  {all_busy} 0 0 {all_idle} 0 0 0 0 0 0"]
    for i, (b, d) in enumerate(zip(core_busy, core_idle)):
        lines.append(f"cpu{i} {b} 0 0 {d} 0 0 0 0 0 0")
    lines.append("intr 1 2 3")
    _write(root, "proc/stat", "\n".join(lines) + "\n")
    fields = ["S"] + ["0"] * 10 + [str(ticks), "0"] + ["0"] * 30
    _write(root, "proc/self/stat", "123 (python3 main) " + " ".join(fields))


def _board(root: Path) -> None:
    _write(root, "proc/meminfo", "MemTotal:  8000000 kB\nMemFree: 1000000 kB\nMemAvailable:  6000000 kB\nSwapTotal: 1000 kB\nSwapFree: 400 kB\n")
    _write(root, "proc/loadavg", "1.50 0.75 0.25 2/300 999\n")
    _write(root, "proc/uptime", "3600.5 7000.0\n")
    _write(root, "proc/self/status", "Name: python3\nVmRSS:  204800 kB\nThreads:  17\n")
    _write(root, "sys/class/thermal/thermal_zone0/type", "soc-thermal\n")
    _write(root, "sys/class/thermal/thermal_zone0/temp", "45250\n")
    _write(root, "sys/class/thermal/thermal_zone10/type", "gpu-thermal\n")
    _write(root, "sys/class/thermal/thermal_zone10/temp", "51000\n")
    _write(root, "sys/class/thermal/thermal_zone2/type", "npu-thermal\n")  # no temp: left out
    for i, (cur, cap, hw) in enumerate([(1800000, 1800000, 1800000), (816000, 1200000, 2400000)]):
        _write(root, f"sys/devices/system/cpu/cpu{i}/cpufreq/scaling_cur_freq", f"{cur}\n")
        _write(root, f"sys/devices/system/cpu/cpu{i}/cpufreq/scaling_max_freq", f"{cap}\n")
        _write(root, f"sys/devices/system/cpu/cpu{i}/cpufreq/cpuinfo_max_freq", f"{hw}\n")
    _write(root, "proc/cpuinfo", "processor\t: 0\nCPU part\t: 0xd05\n\nprocessor\t: 1\nCPU part\t: 0xd0b\n")
    _write(root, "sys/kernel/debug/rknpu/load", "NPU load:  Core0: 12%, Core1:  0%, Core2:  3%,\n")


def test_first_sample_reads_the_board(tmp_path: Path) -> None:
    _board(tmp_path)
    _stat(tmp_path, 100, 900, [50, 50], [450, 450], ticks=10)
    s = system_health.Sampler(root=str(tmp_path), disk_path=str(tmp_path), clock=lambda: 5.0).sample()
    assert s["at"] == 5.0
    assert s["cpu"]["percent"] is None  # needs two samples
    assert s["cpu"]["load"] == [1.5, 0.75, 0.25]
    assert s["cpu"]["cores"] == [
        {"name": "cpu0", "model": "Cortex-A55", "mhz": 1800, "max_mhz": 1800, "hardware_max_mhz": 1800, "kind": "little"},
        {"name": "cpu1", "model": "Cortex-A76", "mhz": 816, "max_mhz": 1200, "hardware_max_mhz": 2400, "kind": "big"},
    ]
    assert s["memory"]["total_bytes"] == 8000000 * 1024
    assert s["memory"]["used_percent"] == 25.0
    assert s["memory"]["swap_used_bytes"] == 600 * 1024
    assert s["temperatures"] == [{"name": "soc", "celsius": 45.2}, {"name": "gpu", "celsius": 51.0}]
    assert s["npu_percent"] == [12, 0, 3]
    assert s["process"]["rss_bytes"] == 204800 * 1024
    assert s["process"]["threads"] == 17
    assert s["uptime_s"] == 3600.5
    assert s["disk"]["total_bytes"] > 0


def test_cpu_percent_comes_from_the_change_between_samples(tmp_path: Path) -> None:
    _board(tmp_path)
    sampler = system_health.Sampler(root=str(tmp_path), disk_path=str(tmp_path))
    _stat(tmp_path, 100, 900, [50, 50], [450, 450], ticks=10)
    sampler.sample()
    # 1000 more jiffies across both cores: 400 busy. cpu0 all busy, cpu1 none.
    _stat(tmp_path, 500, 1500, [450, 50], [450, 950], ticks=210)
    s = sampler.sample()
    assert s["cpu"]["percent"] == 40.0
    assert s["cpu"]["per_core_percent"] == [100.0, 0.0]
    # 200 of the 1000 jiffies, on a 2-core machine: 40% of one core.
    assert s["process"]["cpu_percent"] == 40.0


def test_missing_files_are_left_out(tmp_path: Path) -> None:
    s = system_health.Sampler(root=str(tmp_path), disk_path=str(tmp_path / "missing")).sample()
    assert s["cpu"]["percent"] is None
    assert s["cpu"]["cores"] == []
    assert s["temperatures"] == []
    assert s["npu_percent"] is None
    assert s["disk"] is None
    assert s["uptime_s"] is None


def test_snapshot_keeps_a_bounded_history(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(system_health, "HISTORY_SAMPLES", 3)
    _board(tmp_path)
    _stat(tmp_path, 100, 900, [50, 50], [450, 450], ticks=10)
    times = iter(range(10))
    sampler = system_health.Sampler(root=str(tmp_path), disk_path=str(tmp_path), clock=lambda: float(next(times)))
    first = sampler.snapshot()  # nothing sampled yet: samples once
    assert len(first["history"]) == 1
    for _ in range(4):
        sampler.sample()
    snap = sampler.snapshot()
    assert [h["at"] for h in snap["history"]] == [2.0, 3.0, 4.0]
    assert snap["history"][-1]["max_celsius"] == 51.0
    assert snap["history"][-1]["memory_percent"] == 25.0
    assert snap["history"][-1]["celsius"] == {"soc": 45.2, "gpu": 51.0}
    assert len(snap["history"][-1]["per_core_percent"]) == 2
    assert snap["history"][-1]["npu_percent"] == [12, 0, 3]


def test_npu_cores_are_named_for_their_channels() -> None:
    assert system_health.npuCoreChannels() == {0: "C2", 1: "C3", 2: "C4"}


def test_storage_reports_the_database_and_caches(tmp_path: Path, monkeypatch) -> None:
    import sqlite3

    db_path = tmp_path / "local_state.sqlite"
    monkeypatch.setenv("LOCAL_STATE_DB_PATH", str(db_path))
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE t (x BLOB)")
    conn.executemany("INSERT INTO t VALUES (?)", [(b"x" * 4000,)] * 50)
    conn.commit()
    conn.execute("DELETE FROM t")
    conn.commit()
    conn.close()
    monkeypatch.setattr(system_health, "_storage_cached", None)
    first = system_health.storage()
    assert first["database"]["path"] == str(db_path)
    assert first["database"]["file_bytes"] > 0
    assert first["database"]["free_bytes"] > 0  # the deleted rows' pages
    assert first["disk"]["total_bytes"] > 0
    assert isinstance(first["stores"], list)
    assert system_health.storage() is first  # within a minute: the same answer


def test_big_cores_with_different_top_speeds_are_all_big(tmp_path: Path) -> None:
    # An RK3588 whose two big pairs top out at 2256 and 2352 MHz.
    for i, hw in enumerate([1800000] * 4 + [2352000] * 2 + [2256000] * 2):
        _write(tmp_path, f"sys/devices/system/cpu/cpu{i}/cpufreq/scaling_cur_freq", "1000000\n")
        _write(tmp_path, f"sys/devices/system/cpu/cpu{i}/cpufreq/cpuinfo_max_freq", f"{hw}\n")
    kinds = [c["kind"] for c in system_health._cores(tmp_path)]
    assert kinds == ["little"] * 4 + ["big"] * 4


def _proc(root: Path, pid: int, name: str, ticks: int, *, cmdline: bytes = b"", uid: int = 0, core: int = 3, rss_pages: int = 10, threads: int = 1, task_of: int | None = None) -> None:
    f = ["R"] + ["0"] * 10 + [str(ticks), "0"] + ["0"] * 4 + [str(threads)] + ["0"] * 3 + [str(rss_pages)] + ["0"] * 14 + [str(core)] + ["0"] * 5
    base = f"proc/{task_of}/task/{pid}" if task_of is not None else f"proc/{pid}"
    _write(root, f"{base}/stat", f"{pid} ({name}) " + " ".join(f))
    if task_of is None:
        _write(root, f"{base}/status", f"Name: {name}\nUid:\t{uid}\t{uid}\t{uid}\t{uid}\n")
        (root / base / "cmdline").write_bytes(cmdline)


def test_processes_cpu_from_the_change_and_names_without_arguments(tmp_path: Path) -> None:
    _write(tmp_path, "proc/meminfo", "MemTotal:  8000000 kB\nMemAvailable:  6000000 kB\n")
    _proc(tmp_path, 1, "systemd", 0, cmdline=b"/sbin/init\0splash\0")
    _proc(tmp_path, 50, "python3", 0, cmdline=b"/usr/bin/python3\0-u\0/opt/sorter/main.py\0--token\0secret\0", threads=12)
    _proc(tmp_path, 60, "python3", 0, cmdline=b"python3\0-c\0import secret\0")
    _proc(tmp_path, 70, "kworker/0:1", 0)
    _proc(tmp_path, 51, "python3", 0, task_of=50)
    _proc(tmp_path, 52, "python3", 0, task_of=50)
    clock = [100.0]

    def sleep(s: float) -> None:
        clock[0] += s
        # Over the wait (0.5 s at 100 ticks/s): pid 50 used 50 ticks, one thread all of them.
        _proc(tmp_path, 50, "python3", 50, cmdline=b"/usr/bin/python3\0-u\0/opt/sorter/main.py\0--token\0secret\0", threads=12)
        _proc(tmp_path, 51, "python3", 50, core=6, task_of=50)

    table = system_health.ProcessTable(root=str(tmp_path), self_pid=50, thread_names=lambda: {51: "perception-c4"}, clock=lambda: clock[0], sleep=sleep)
    table._tck = 100
    snap = table.snapshot()
    by = {p["pid"]: p for p in snap["processes"]}
    assert by[50]["cpu_percent"] == 100.0  # a share of one core
    assert by[50]["command"] == "python3 main.py"
    assert "secret" not in str(snap)
    assert by[60]["command"] == "python3 -c"
    assert by[1]["command"] == "init"
    assert by[70]["command"] == "kworker/0:1"  # a kernel thread: no command line
    assert by[50]["threads"] == 12 and by[50]["rss_bytes"] == 10 * table._page
    assert by[1]["user"] is not None
    threads = {t["tid"]: t for t in snap["backend"]["threads"]}
    assert threads[51] == {"tid": 51, "name": "perception-c4", "state": "R", "core": 6, "cpu_percent": 100.0}
    assert threads[52]["name"] == "python3" and threads[52]["cpu_percent"] == 0.0
    assert snap["memory_total_bytes"] == 8000000 * 1024
