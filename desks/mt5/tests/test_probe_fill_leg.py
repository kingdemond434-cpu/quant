"""The probe tier's fill leg (brain Q53, Audit ruling 2026-12-01 item 3): a probe that trades is
judged on its own fills since admission once it has FILL_MIN_N of them."""
from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import research.probe_tier as pt

NOW = datetime(2026, 11, 27, 1, 0, tzinfo=UTC)
KEY = "EURCHF.carry.asia"


@pytest.fixture(autouse=True)
def _open_class(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pt, "_class_refusal", lambda s: None)
    monkeypatch.setattr(pt, "_banned", lambda f: None)


def _clock(n: int, cum: float) -> dict:
    return {"n": n, "cum_r": cum, "exp_r": cum / n, "forward_t": 2.0, "status": "ACTIVE",
            "spread_basis": "fill_hour_03", "first_entry": "a", "last_entry": "z"}


def _fills(rs: list[float], start: datetime = NOW) -> list[dict]:
    return [{"time": (start + timedelta(hours=i + 1)).isoformat(), "r": r}
            for i, r in enumerate(rs)]


def _admitted() -> dict:
    _, state, _ = pt.step({KEY: _clock(30, 7.5)}, {}, now=NOW)
    assert state["rows"][KEY]["status"] == "LIVE"
    return state


def test_fill_demote_pure() -> None:
    assert pt.fill_demote([-1.0] * 4, 0.25, 1.0) is None                # < FILL_MIN_N
    assert "< 0" in pt.fill_demote([0.5, -1, -1, 0.5, 0.4], 0.25, 1.0)
    # positive but far below paper with a tight spread: divergence leg
    assert "diverge" in pt.fill_demote([0.01] * 30, 0.6, 0.25)
    # positive and within 2 SE of paper: stays
    assert pt.fill_demote([0.3, -0.2, 0.8, 0.1, 0.4], 0.25, 1.0) is None
    # above paper never demotes (Rule 1: only the downside takes risk away)
    assert pt.fill_demote([2.0] * 10, 0.25, 1.0) is None


def test_fills_since_admission_only_and_finite_only() -> None:
    rows = [{"time": "2026-11-26T00:00:00+00:00", "r": -5},
            {"time": "2026-11-28T00:00:00+00:00", "r": 0.5},
            {"time": "2026-11-28T01:00:00+00:00", "r": "nan"},
            {"time": "2026-11-28T02:00:00+00:00", "r": True},
            {"time": "2026-11-28T03:00:00+00:00", "r": None},
            {"time": None, "r": 1.0}]
    assert pt.fills_since(rows, "2026-11-27T00:00:00+00:00") == [0.5]
    assert pt.fills_since(rows, None) == [-5.0, 0.5, 1.0]


def test_losing_fills_demote_a_live_probe_that_paper_still_likes() -> None:
    state = _admitted()
    later = NOW + timedelta(days=2)
    art, state, events = pt.step({KEY: _clock(32, 8.1)}, state, now=later,
                                 fills={KEY: _fills([-1.0, -1.0, 0.4, -1.0, 0.2])})
    assert KEY not in art["live"]
    assert state["rows"][KEY]["status"] == "DEMOTED"
    assert "live fills" in art["demoted"][KEY]["why"]
    assert [e for e in events if e["event"] == "demote"]


def test_no_fills_keeps_the_shadow_sprt_and_says_unmeasured() -> None:
    state = _admitted()
    art, state, _ = pt.step({KEY: _clock(32, 8.1)}, state, now=NOW + timedelta(days=2))
    assert KEY in art["live"]
    assert state["rows"][KEY]["fill_status"].startswith("UNMEASURED")


def test_fills_before_admission_do_not_count() -> None:
    state = _admitted()
    old = _fills([-1.0] * 6, start=NOW - timedelta(days=3))
    art, _, _ = pt.step({KEY: _clock(32, 8.1)}, state, now=NOW + timedelta(days=1),
                        fills={KEY: old})
    assert KEY in art["live"]


def test_load_fills_reads_keyed_rows_from_both_ledgers(tmp_path: Path) -> None:
    a, b = tmp_path / "live_ledger.jsonl", tmp_path / "live_ledger_prop.jsonl"
    a.write_text("\n".join(json.dumps(r) for r in [
        {"time": "2026-11-28T00:00:00+00:00", "sleeve": KEY, "r_multiple": 0.4},
        {"time": "2026-11-28T01:00:00+00:00", "sleeve": KEY, "r_multiple": 0.4,
         "r_unreconstructible": True},
        {"time": "2026-11-28T01:00:00+00:00", "sleeve": "other", "r_multiple": 1.0},
    ]) + "\nnot json\n")
    b.write_text(json.dumps({"recorded_at": "2026-11-28T02:00:00+00:00", "key": KEY,
                             "r_multiple": -0.2}) + "\n" +
                 json.dumps({"recorded_at": "2026-11-28T03:00:00+00:00", "key": KEY,
                             "r_multiple": None}) + "\n")
    got = pt.load_fills([KEY], paths=(a, b, tmp_path / "absent.jsonl"))
    assert [f["r"] for f in got[KEY]] == [0.4, -0.2]
    assert pt.load_fills([], paths=(a,)) == {}
