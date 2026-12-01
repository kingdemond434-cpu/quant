"""The scoreboard reports every promise against the box, and UNMEASURED is never MET."""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("scoreboard", REPO / "scripts" / "scoreboard.py")
assert _spec and _spec.loader
sb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sb)

NOW = dt.datetime(2026, 12, 1, 19, 0, tzinfo=dt.UTC)  # a Tuesday


def _w(root: Path, rel: str, doc: object, age_h: float = 0.0) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc) if not isinstance(doc, str) else doc, encoding="utf-8")
    t = NOW.timestamp() - age_h * 3600
    os.utime(p, (t, t))


def _line(check: dict) -> dict:
    return {"id": "x", "check": check}


def test_the_committed_spec_parses_and_every_line_has_a_known_kind():
    spec = json.loads((REPO / "ops" / "scoreboard" / "promises.json").read_text("utf-8"))
    kinds = {
        "file_age",
        "json",
        "json_all",
        "none_open",
        "count_rows",
        "jsonl_count",
        "disk",
        "dir_fresh",
        "unmeasured",
    }
    ids = [ln["id"] for ln in spec["lines"]]
    assert len(ids) == len(set(ids))
    for ln in spec["lines"]:
        assert ln["check"]["kind"] in kinds, ln["id"]
        assert ln.get("floor") and ln.get("source") and ln.get("owner"), ln["id"]


def test_judge_below_floor_is_below(tmp_path):
    _w(tmp_path, "r/JR.json", {"first_judged_per_day": 1724.0})
    r = sb.check(
        _line(
            {
                "kind": "json",
                "file": "r/JR.json",
                "path": "first_judged_per_day",
                "op": "ge",
                "value": 100000,
                "max_age_h": 3,
            }
        ),
        tmp_path,
        NOW,
    )
    assert r["status"] == "BELOW" and r["value"] == 1724.0


def test_missing_or_stale_is_unmeasured_never_met(tmp_path):
    c = {"kind": "json", "file": "r/JR.json", "path": "v", "op": "ge", "value": 0, "max_age_h": 3}
    assert sb.check(_line(c), tmp_path, NOW)["status"] == "UNMEASURED"
    _w(tmp_path, "r/JR.json", {"v": 5}, age_h=4)
    assert sb.check(_line(c), tmp_path, NOW)["status"] == "UNMEASURED"
    assert (
        sb.check(_line({"kind": "unmeasured", "why": "x"}), tmp_path, NOW)["status"] == "UNMEASURED"
    )


def test_open_incident_and_live_sleeves(tmp_path):
    _w(tmp_path, "s.json", {"incidents": {"a": {"open": False}, "cores_idle": {"open": True}}})
    r = sb.check(
        _line({"kind": "none_open", "file": "s.json", "path": "incidents", "max_age_h": 1}),
        tmp_path,
        NOW,
    )
    assert r["status"] == "BELOW" and r["value"] == ["cores_idle"]
    _w(
        tmp_path,
        "sl.json",
        {
            "sleeves": [
                {"status": "LIVE", "risk_frac": 0.01},
                {"status": "LIVE", "risk_frac": 0},
                {"status": "RETIRED", "risk_frac": 0.02},
            ]
        },
    )
    r = sb.check(
        _line(
            {
                "kind": "count_rows",
                "file": "sl.json",
                "rows": "sleeves",
                "where": {"status": "LIVE"},
                "positive": "risk_frac",
                "op": "ge",
                "value": 13,
                "max_age_h": 26,
            }
        ),
        tmp_path,
        NOW,
    )
    assert r["status"] == "BELOW" and r["value"] == 1


def test_sent_intents_count_in_window_and_weekend_is_closed(tmp_path):
    rows = [
        {"at": "2026-12-01T10:00:00+00:00", "status": "SENT", "armed": True},
        {"at": "2026-11-29T10:00:00+00:00", "status": "SENT", "armed": True},
        {"at": "2026-12-01T11:00:00+00:00", "status": "WOULD_SEND", "armed": True},
    ]
    _w(tmp_path, "i.jsonl", "\n".join(json.dumps(r) for r in rows) + "\n")
    c = {
        "kind": "jsonl_count",
        "file": "i.jsonl",
        "ts": "at",
        "where": {"status": "SENT", "armed": True},
        "window_h": 24,
        "op": "ge",
        "value": 1,
        "trading_days_only": True,
    }
    r = sb.check(_line(c), tmp_path, NOW)
    assert r["status"] == "MET" and r["value"] == 1
    sat = dt.datetime(2026, 12, 5, 12, 0, tzinfo=dt.UTC)
    assert sb.check(_line(c), tmp_path, sat)["status"] == "NOT_DUE"


def test_free_text_is_withheld_and_the_board_is_written(tmp_path):
    assert sb.safe("PROBLEM") == "PROBLEM"
    assert sb.safe("host 10.0.0.1 down") == "withheld"
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"lines": [{"id": "a", "check": {"kind": "unmeasured"}}]}), "utf-8")
    out = tmp_path / "SB.json"
    assert sb.main(["--root", str(tmp_path), "--spec", str(spec), "--out", str(out)]) == 0
    doc = json.loads(out.read_text("utf-8"))
    assert doc["tally"] == {"MET": 0, "BELOW": 0, "UNMEASURED": 1, "NOT_DUE": 0}
    assert doc["met_share"] == 0.0
