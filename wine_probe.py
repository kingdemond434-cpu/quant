"""Does a Windows-Python tree run here? One line per trouble spot; the same file runs on Windows,
under Wine and on plain Linux, so the three can be compared. Uses no data and no network.

    python wine_probe.py --out result.json
"""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import json
import mmap
import os
import platform
import sqlite3
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

NT = os.name == "nt"
ROWS: list[dict] = []


def spot(name: str, windows_only: bool = False):
    def deco(fn):
        if windows_only and not NT:
            ROWS.append({"spot": name, "result": "N/A"})
            return fn
        t = time.perf_counter()
        try:
            got = fn()
            row = {"spot": name, "result": "PASS", "detail": str(got)[:300]}
        except BaseException as e:
            row = {"spot": name, "result": "FAIL", "detail": f"{type(e).__name__}: {e}"[:300],
                   "at": traceback.format_exc().strip().splitlines()[-3][:160]}
        row["s"] = round(time.perf_counter() - t, 3)
        ROWS.append(row)
        print(json.dumps(row), flush=True)
        return fn
    return deco


def work(seed: int) -> float:
    """The judge's kind of load: resampled bar returns, rolling statistics, group-bys."""
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(seed)
    r = pd.Series(rng.standard_t(4, 120_000) * 1e-3)
    day = np.arange(r.size) // 24
    acc = 0.0
    for w in (12, 24, 48, 96, 192):
        z = (r - r.rolling(w).mean()) / r.rolling(w).std()
        pnl = (np.sign(z.shift(1)).fillna(0) * r).groupby(day).sum().to_numpy()
        idx = rng.integers(0, pnl.size, (400, pnl.size))
        m = pnl[idx]
        acc += float((m.mean(1) / m.std(1)).std())
    return acc


def pool_s(workers: int, jobs: int = 16) -> float:
    with ProcessPoolExecutor(workers) as p:
        list(p.map(abs, range(workers * 2)))        # start-up is measured apart from the work
        t = time.perf_counter()
        list(p.map(work, range(jobs)))
        return round(time.perf_counter() - t, 2)


def run(*a: str, **k) -> str:
    r = subprocess.run(a, capture_output=True, text=True, timeout=120, **k)
    if r.returncode:
        raise RuntimeError(f"rc {r.returncode}: {(r.stderr or r.stdout)[-200:]}")
    return r.stdout.strip()[:200]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    out = ap.parse_args().out
    tmp = Path(tempfile.mkdtemp())

    @spot("scientific imports")
    def _():
        import duckdb
        import numpy
        import pandas
        import pyarrow
        import scipy
        import sklearn
        return numpy.__version__, pandas.__version__, scipy.__version__, pyarrow.__version__, sklearn.__version__, duckdb.__version__

    @spot("os.replace over an existing file")
    def _():
        (tmp / "a").write_text("1")
        (tmp / "b").write_text("2")
        os.replace(tmp / "a", tmp / "b")
        assert (tmp / "b").read_text() == "1"

    @spot("path over 260 characters with \\\\?\\ prefix", True)
    def _():
        d = Path("\\\\?\\" + str(tmp)) / ("x" * 120) / ("y" * 120)
        d.mkdir(parents=True)
        (d / "f").write_text("1")
        assert (d / "f").read_text() == "1"

    @spot("msvcrt byte lock is exclusive across processes", True)
    def _():
        import msvcrt
        p = tmp / "lock"
        p.write_bytes(b"0")
        with p.open("r+b") as fh:
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            code = f"import msvcrt;f=open(r'{p}','r+b');msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)"
            assert subprocess.run([sys.executable, "-c", code], capture_output=True).returncode != 0, "second taker got it"

    @spot("named mutex seen by another process", True)
    def _():
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        h = k.CreateMutexW(None, True, "Local\\wine-probe")
        code = ("import ctypes;k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateMutexW(None,False,'Local\\\\wine-probe');"
                "raise SystemExit(0 if ctypes.get_last_error()==183 else 1)")
        assert h and subprocess.run([sys.executable, "-c", code]).returncode == 0

    @spot("SQLite WAL, two connections")
    def _():
        a, b = (sqlite3.connect(tmp / "w.sqlite") for _ in "ab")
        assert a.execute("pragma journal_mode=wal").fetchone()[0] == "wal"
        a.execute("create table t(x)")
        a.executemany("insert into t values(?)", ((i,) for i in range(10_000)))
        a.commit()
        assert b.execute("select count(*) from t").fetchone()[0] == 10_000

    @spot("parquet write and read")
    def _():
        import numpy as np
        import pandas as pd
        d = pd.DataFrame({"t": pd.date_range("2020", periods=200_000, freq="h", tz="UTC"), "x": np.arange(200_000.0)})
        d.to_parquet(tmp / "p.parquet")
        assert pd.read_parquet(tmp / "p.parquet").equals(d)

    @spot("shared memory map")
    def _():
        (tmp / "m").write_bytes(bytes(4096))
        with (tmp / "m").open("r+b") as f, mmap.mmap(f.fileno(), 0) as m:
            m[0:3] = b"abc"
            m.flush()
        assert (tmp / "m").read_bytes()[:3] == b"abc"

    @spot("psutil memory, disk, process list")
    def _():
        import psutil
        assert psutil.virtual_memory().total > 1 << 30
        me = psutil.Process()
        return psutil.virtual_memory().total >> 30, psutil.cpu_count(), len(psutil.pids()), me.memory_info().rss >> 20, me.cmdline()[-1]

    @spot("kill a process tree")
    def _():
        import psutil
        code = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']);time.sleep(60)"
        p = subprocess.Popen([sys.executable, "-c", code])
        for _ in range(60):
            time.sleep(0.5)
            if kids := psutil.Process(p.pid).children(recursive=True):
                break
        else:
            raise RuntimeError("child never visible")
        for q in [*kids, psutil.Process(p.pid)]:
            q.kill()
        p.wait(20)
        assert not any(q.is_running() and q.status() != "zombie" for q in kids)

    @spot("creation flags: low priority, no window, new group", True)
    def _():
        import psutil
        p = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(8)"], creationflags=0x4000 | 0x200 | 0x08000000)
        n = psutil.Process(p.pid).nice()
        p.kill()
        assert int(n) == 0x4000, n

    @spot("cmd.exe batch file with redirect", True)
    def _():
        (tmp / "t.cmd").write_text('@echo off\r\ncd /d %~dp0\r\nset "X=ok"\r\necho %X% >>"o.log" 2>&1\r\nexit /b 0\r\n')
        run("cmd", "/c", str(tmp / "t.cmd"))
        assert "ok" in (tmp / "o.log").read_text()

    @spot("powershell.exe runs a cmdlet", True)
    def _():
        assert "42" in run("powershell", "-NoProfile", "-Command", "Write-Output (40+2)")

    @spot("schtasks /query", True)
    def _():
        return run("schtasks", "/query")

    @spot("schtasks /create then /run", True)
    def _():
        run("schtasks", "/create", "/f", "/tn", "probe", "/sc", "once", "/st", "23:59", "/tr", "cmd /c echo 1")
        return run("schtasks", "/run", "/tn", "probe")

    @spot("git on PATH")
    def _():
        return run("git", "--version")

    @spot("time zones")
    def _():
        from datetime import datetime
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Berlin")).isoformat()

    @spot("TLS sockets and asyncio")
    def _():
        import asyncio
        import ssl
        ssl.create_default_context()
        return asyncio.run(asyncio.sleep(0.01, "ok"))

    @spot("MetaTrader5 package imports", True)
    def _():
        import MetaTrader5
        return MetaTrader5.__version__

    for mod in ("sandbox_job", "proctree", "cpu_admission", "git_writer_lock", "realtime_plane", "file_holders",
                "platform_paths", "job_supervisor", "release"):
        @spot(f"import libs.ops.{mod}")
        def _(mod=mod):
            __import__(f"libs.ops.{mod}")

    @spot("same numbers as every other platform")
    def _():
        return repr(work(7))

    speed: dict = {}

    @spot("speed: one process")
    def _():
        t = time.perf_counter()
        for i in range(4):
            work(i)
        speed["serial_s_per_job"] = round((time.perf_counter() - t) / 4, 3)
        return speed

    @spot("speed: interpreter start plus pandas import")
    def _():
        t = time.perf_counter()
        for _ in range(3):
            subprocess.run([sys.executable, "-c", "import pandas"], check=True)
        speed["start_s"] = round((time.perf_counter() - t) / 3, 2)
        return speed["start_s"]

    @spot("speed: process pool, 1/2/4 workers")
    def _():
        for w in (1, 2, 4):
            speed[f"pool{w}_s"] = pool_s(w)
        return speed

    @spot("speed: 3,000 small files written, replaced, read")
    def _():
        t = time.perf_counter()
        for i in range(3000):
            p = tmp / f"s{i}"
            p.with_suffix(".tmp").write_text("x" * 200)
            os.replace(p.with_suffix(".tmp"), p)
            p.read_text()
        speed["files_s"] = round(time.perf_counter() - t, 2)
        return speed["files_s"]

    n = {k: sum(r["result"] == k for r in ROWS) for k in ("PASS", "FAIL", "N/A")}
    with contextlib.suppress(OSError):
        out.write_text(json.dumps({"platform": platform.platform(), "python": sys.version, "cpus": os.cpu_count(),
                                   "count": n, "speed": speed, "rows": ROWS}, indent=1), encoding="utf-8")
    print(json.dumps({"count": n, "speed": speed}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
