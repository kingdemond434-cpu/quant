"""The desk's SCOREBOARD: every recorded goal and promise, checked against the box, every hour.

WHY (zuck 2026-12-01 19:10Z): "everything needs a scorecard and actual actions, not promises".
Promises were recorded in memory, ledgers and threads, then sat unmeasured while the box drifted
(the judge at 1.7k first verdicts a day against a 100k floor; FTMO idle on NO_BOOK; the adopter
exiting 2 since 11-27). Nothing compared them with the box, so nobody saw the gap until zuck did.

WHAT IT IS. `ops/scoreboard/promises.json` holds one line per promise: its source, a floor and a
check. This script evaluates every line against the files the box already writes and publishes
`desks/mt5/reports/SCOREBOARD.json` (MET / BELOW / UNMEASURED per line). The state publisher
pushes desks/mt5/reports/ every ~15 minutes, so cloud Claude reads it without the box's help.

RULES. Read only, stdlib only, never opens a terminal, never sizes or gates anything. A file that
is missing, unreadable or stale is UNMEASURED, and UNMEASURED is never MET. Values in the output
are numbers and short codes only (no free text from box files). Repairs are named per line and run
by the organs that own them; this script reports, so a failing line is seen within the hour.
Exit 0 always when it wrote the board (a BELOW line is news, not a crash); 1 if it could not write.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "ops" / "scoreboard" / "promises.json"
OUT_REL = "desks/mt5/reports/SCOREBOARD.json"
_CODE = re.compile(r"[A-Za-z0-9_.:+-]{1,48}")
_DOTTED_QUAD = re.compile(r"\d{1,3}(\.\d{1,3}){3}")


def _now() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


def _iso(t: dt.datetime) -> str:
    return t.astimezone(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def safe(x: Any) -> Any:
    """A value fit for the board: numbers and booleans as they are, short codes, else withheld."""
    if x is None or isinstance(x, bool | int | float):
        return x
    s = str(x).strip()
    return s if _CODE.fullmatch(s) and not _DOTTED_QUAD.search(s) else "withheld"


def _age_h(p: Path, now: dt.datetime) -> float | None:
    try:
        return round((now.timestamp() - p.stat().st_mtime) / 3600.0, 3)
    except OSError:
        return None


def _load(p: Path) -> Any:
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def _get(doc: Any, path: str) -> Any:
    cur = doc
    for k in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


def _cmp(v: Any, op: str, want: Any) -> bool:
    try:
        if op == "ge":
            return v is not None and float(v) >= float(want)
        if op == "le":
            return v is not None and float(v) <= float(want)
        if op == "eq":
            return v == want
        if op == "in":
            return v in want
        if op == "not_in":
            return v is not None and v not in want
    except (TypeError, ValueError):
        return False
    raise ValueError(f"unknown op {op}")


def _trading_day(now: dt.datetime) -> bool:
    """FX week: closed from Friday 22:00 UTC to Sunday 22:00 UTC."""
    wd, h = now.weekday(), now.hour
    return not (wd == 5 or (wd == 4 and h >= 22) or (wd == 6 and h < 22))


def _parse_ts(s: Any) -> dt.datetime | None:
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.UTC)


def _tail_lines(p: Path, max_bytes: int = 8_000_000) -> list[str]:
    with p.open("rb") as fh:
        fh.seek(0, os.SEEK_END)
        size = fh.tell()
        fh.seek(max(0, size - max_bytes))
        data = fh.read()
    lines = data.decode("utf-8", "replace").splitlines()
    return lines[1:] if size > max_bytes else lines


def _has_file_newer(d: Path, cutoff: float, budget: int = 200_000) -> bool:
    """True as soon as one file under `d` is newer than `cutoff` (early exit, bounded walk)."""
    seen = 0
    for root_, _dirs, files in os.walk(d):
        for f in files:
            seen += 1
            if seen > budget:
                return False
            try:
                if os.stat(os.path.join(root_, f)).st_mtime > cutoff:
                    return True
            except OSError:
                continue
    return False


def check(line: dict[str, Any], root: Path, now: dt.datetime) -> dict[str, Any]:
    c = line.get("check") or {}
    kind = c.get("kind")
    res: dict[str, Any] = {"status": "UNMEASURED", "value": None, "why": None}

    def stale(p: Path) -> str | None:
        a = _age_h(p, now)
        if a is None:
            return f"absent:{c.get('file') or c.get('dir')}"
        mx = c.get("max_age_h")
        if mx is not None and a > float(mx):
            return f"stale:{a}h>{mx}h"
        return None

    if kind == "unmeasured":
        res["why"] = "no_box_measure_yet"
        return res
    if kind == "file_age":
        p = root / c["file"]
        a = _age_h(p, now)
        res["value"] = a
        if a is None:
            res["why"] = "absent"
        else:
            res["status"] = "MET" if a <= float(c["max_age_h"]) else "BELOW"
            res["why"] = f"age_h:{a}"
        return res
    if kind in ("json", "json_all", "none_open", "count_rows"):
        p = root / c["file"]
        s = stale(p)
        doc = _load(p)
        if s or doc is None:
            res["why"] = s or "unreadable"
            return res
        if kind == "json":
            v = _get(doc, c["path"])
            res["value"] = safe(v)
            res["status"] = "MET" if _cmp(v, c["op"], c["value"]) else "BELOW"
            return res
        if kind == "json_all":
            vals, ok = {}, True
            for t in c["tests"]:
                v = _get(doc, t["path"])
                vals[t["path"]] = safe(v)
                ok = ok and _cmp(v, t["op"], t["value"])
            res["value"], res["status"] = vals, ("MET" if ok else "BELOW")
            return res
        if kind == "none_open":
            inc = _get(doc, c["path"])
            if not isinstance(inc, dict):
                res["why"] = "no_incidents_block"
                return res
            opened = sorted(k for k, v in inc.items() if isinstance(v, dict) and v.get("open"))
            res["value"] = [safe(k) for k in opened]
            res["status"] = "BELOW" if opened else "MET"
            return res
        rows = _get(doc, c["rows"]) if c.get("rows") else doc
        if isinstance(rows, dict):
            rows = list(rows.values())
        if not isinstance(rows, list):
            res["why"] = "no_rows"
            return res
        n = 0
        for r in rows:
            if not isinstance(r, dict) or any(r.get(k) != v for k, v in (c.get("where") or {}).items()):
                continue
            if c.get("positive"):
                try:
                    if not float(r.get(c["positive"]) or 0) > 0:
                        continue
                except (TypeError, ValueError):
                    continue
            n += 1
        res["value"] = n
        res["status"] = "MET" if _cmp(n, c["op"], c["value"]) else "BELOW"
        return res
    if kind == "jsonl_count":
        if c.get("trading_days_only") and not _trading_day(now):
            res.update(status="NOT_DUE", why="market_closed")
            return res
        p = root / c["file"]
        if not p.exists():
            res["why"] = "absent"
            return res
        since = now - dt.timedelta(hours=float(c["window_h"]))
        n = 0
        try:
            for ln in _tail_lines(p):
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue
                if not isinstance(r, dict) or any(r.get(k) != v for k, v in (c.get("where") or {}).items()):
                    continue
                t = _parse_ts(r.get(c.get("ts", "at")))
                if t is not None and t >= since:
                    n += 1
        except OSError:
            res["why"] = "unreadable"
            return res
        res["value"] = n
        res["status"] = "MET" if _cmp(n, c["op"], c["value"]) else "BELOW"
        return res
    if kind == "disk":
        try:
            u = shutil.disk_usage(c["path"])
        except OSError:
            res["why"] = "no_such_drive"
            return res
        pct = round(100.0 * u.used / u.total, 2)
        res["value"] = pct
        res["status"] = "MET" if pct <= float(c["max_used_pct"]) else "BELOW"
        return res
    if kind == "dir_fresh":
        d = root / c["dir"]
        if not d.is_dir():
            res["why"] = "absent"
            return res
        mx = float(c["max_age_h"]) * 3600.0
        targets = [x for x in d.iterdir() if x.is_dir()] if c.get("each_subdir") else [d]
        stale_ones = []
        cutoff = now.timestamp() - mx
        for t in targets:
            if not _has_file_newer(t, cutoff):
                stale_ones.append(t.name)
        res["value"] = {"checked": len(targets), "stale": [safe(s) for s in sorted(stale_ones)]}
        res["status"] = "MET" if targets and not stale_ones else "BELOW"
        return res
    res["why"] = f"unknown_kind:{safe(kind)}"
    return res


def build(root: Path, spec: dict[str, Any], now: dt.datetime) -> dict[str, Any]:
    out_lines = []
    for line in spec.get("lines", []):
        try:
            r = check(line, root, now)
        except Exception as exc:  # one bad line never blanks the board
            r = {"status": "UNMEASURED", "value": None, "why": f"check_error:{type(exc).__name__}"}
        out_lines.append({"id": line["id"], "owner": line.get("owner"), "floor": line.get("floor"),
                          "promise": line.get("promise"), "repair": line.get("repair"), **r})
    tally = {k: sum(1 for x in out_lines if x["status"] == k)
             for k in ("MET", "BELOW", "UNMEASURED", "NOT_DUE")}
    due = len(out_lines) - tally["NOT_DUE"]
    return {"schema": "scoreboard/1", "at": _iso(now), "n_lines": len(out_lines), "tally": tally,
            "met_share": round(tally["MET"] / due, 3) if due else None,
            "rule": "UNMEASURED is never MET; a BELOW line is reported every hour until it is MET",
            "lines": out_lines}


def write(path: Path, doc: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1)
            fh.write("\n")
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT, help="tree to measure (default: this repo)")
    ap.add_argument("--spec", type=Path, default=SPEC)
    ap.add_argument("--out", type=Path, default=None, help=f"default: <root>/{OUT_REL}")
    a = ap.parse_args(argv)
    spec = _load(a.spec)
    if not isinstance(spec, dict):
        print(f"scoreboard: spec unreadable: {a.spec}", file=sys.stderr)
        return 1
    doc = build(a.root, spec, _now())
    try:
        write(a.out or (a.root / OUT_REL), doc)
    except OSError as exc:
        print(f"scoreboard: could not write: {exc}", file=sys.stderr)
        return 1
    t = doc["tally"]
    print(f"scoreboard: {t['MET']} met, {t['BELOW']} below, {t['UNMEASURED']} unmeasured, "
          f"{t['NOT_DUE']} not due, of {doc['n_lines']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
