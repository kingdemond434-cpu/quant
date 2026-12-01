"""The probe tier's fill leg (brain Q53; Audit ruling 2026-12-01 item 3 as amended 16:03Z and
16:04Z): paired fill-vs-paper shortfall, the losing leg on fill R, and unmatched fills judged by
the desk matcher's leave-one-out health."""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[1]
for _p in (str(DESK), str(DESK / "research"), str(DESK.parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import research.probe_tier as pt  # noqa: E402

NOW = datetime(2026, 11, 27, 12, 0, tzinfo=UTC)
ADMIT = NOW - timedelta(hours=20)
KEY = "EURCHF.carry.asia"


@pytest.fixture(autouse=True)
def _open_class(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pt, "_class_refusal", lambda s: None)
    monkeypatch.setattr(pt, "_banned", lambda f: None)


def _times(k: int, start: datetime = ADMIT) -> list[datetime]:
    return [start + timedelta(hours=1 + 3 * i) for i in range(k)]


def _clock(paper: list[float], *, offset_h: float = 0.0, start: datetime = ADMIT) -> dict:
    ts = _times(len(paper), start)
    tail = [[(t + timedelta(hours=offset_h)).strftime("%Y-%m-%d %H:%M"), r]
            for t, r in zip(ts, paper, strict=True)]
    n, cum = 30 + len(paper), 7.5 + sum(paper)
    return {"n": n, "cum_r": cum, "exp_r": cum / n, "forward_t": 2.0, "status": "ACTIVE",
            "spread_basis": "fill_hour_03", "first_entry": "a", "last_entry": "z",
            "r_tail": tail, "broker_offset_h": offset_h}


def _fills(rs: list[float | None], *, start: datetime = ADMIT, shift_min: int = 5,
           unmatched: int = 0) -> list[dict]:
    out = []
    for i, (t, r) in enumerate(zip(_times(len(rs), start), rs, strict=True)):
        e = t + timedelta(minutes=shift_min if i >= unmatched else 600)
        out.append({"entry_time": e.isoformat(), "time": (e + timedelta(hours=1)).isoformat(),
                    "r": r})
    return out


def _live(sigma: float = 1.0) -> dict:
    return {"status": "LIVE", "admitted_at": ADMIT.isoformat(), "sigma": sigma}


def _healthy_desk(k: int = 5, per: int = 5) -> tuple[dict, dict, dict]:
    """k other LIVE probes whose fills all match their paper trades (k*per desk fills)."""
    prev, clocks, fills = {}, {}, {}
    for j in range(k):
        key = f"OTHER{j}.carry.asia"
        prev[key] = _live()
        clocks[key] = _clock([0.3] * per)
        fills[key] = _fills([0.3] * per)
    return prev, clocks, fills


# ---------------------------------------------------------------- pure pieces
def test_paper_trades_convert_the_broker_stamp() -> None:
    row = _clock([0.5, -1.0], offset_h=3.0)
    got = pt.paper_trades(row)
    assert [t for t, _ in got] == [t.replace(second=0) for t in _times(2)]
    assert [r for _, r in got] == [0.5, -1.0]


def test_pair_fills_nearest_unused_within_tolerance() -> None:
    paper = pt.paper_trades(_clock([0.5, 0.2, -1.0]))
    fills = pt.fills_since(_fills([0.4, 0.1, -1.0]), None)
    assert [round(d, 6) for d in pt.pair_fills(fills, paper)] == [-0.1, -0.1, 0.0]
    far = pt.fills_since(_fills([0.4], shift_min=pt.FILL_MATCH_TOL_MIN + 1), None)
    assert pt.pair_fills(far, paper[:1]) == [None]
    no_entry = [{"entry": None, "exit": NOW, "r": 0.1}]
    assert pt.pair_fills(no_entry, paper) == [None]
    # two fills on one paper trade: the second is unmatched
    twice = pt.fills_since(_fills([0.4]) + _fills([0.4]), None)
    assert pt.pair_fills(twice, paper[:1])[1] is None


def test_paired_demote_margin_and_se() -> None:
    assert pt.paired_demote([-1.0] * 4)[0] is None                         # < FILL_MIN_N
    why, m = pt.paired_demote([-0.6, -0.5, -0.7, -0.6, -0.55])
    assert why and "paired shortfall" in why and m["d_sd_assumed"] == pt.FILL_D_SD_FLOOR
    assert pt.paired_demote([-0.05] * 10)[0] is None                       # inside the margin
    assert pt.paired_demote([0.5] * 10)[0] is None                         # one-sided
    assert pt.paired_demote([-0.3, 0.2, -0.4, 0.1, -0.2])[0] is None       # not 2 SE below


def test_ts_reads_epoch_ms_and_seconds() -> None:
    assert pt._ts("1732406400000") == datetime(2024, 11, 24, tzinfo=UTC)
    assert pt._ts(1732406400) == datetime(2024, 11, 24, tzinfo=UTC)
    assert pt._ts(True) is None and pt._ts("garbage") is None


def test_fills_since_admission_only_and_finite_only() -> None:
    rows = [{"time": "2026-11-26T00:00:00+00:00", "r": -5},
            {"time": "2026-11-28T00:00:00+00:00", "r": 0.5},
            {"time": "2026-11-28T01:00:00+00:00", "r": "nan"},
            {"time": "2026-11-28T02:00:00+00:00", "r": True},
            {"time": "2026-11-28T03:00:00+00:00", "r": None},
            {"time": None, "r": 1.0}]
    assert [f["r"] for f in pt.fills_since(rows, "2026-11-27T00:00:00+00:00")] == [0.5]
    assert [f["r"] for f in pt.fills_since(rows, None)] == [-5.0, 0.5, 1.0]
    # the entry time decides when present
    e = [{"entry_time": "2026-11-26T23:00:00+00:00", "time": "2026-11-27T02:00:00+00:00",
          "r": 1.0}]
    assert pt.fills_since(e, "2026-11-27T00:00:00+00:00") == []


# ---------------------------------------------------------------- the judge
def test_healthy_matcher_paired_shortfall_demotes() -> None:
    prev, clocks, fills = _healthy_desk()
    prev[KEY], clocks[KEY] = _live(), _clock([0.5] * 6)
    fills[KEY] = _fills([-0.2] * 6)                       # each trade 0.7R worse than paper
    judged, matcher = pt.judge_fills(prev, clocks, fills, now=NOW, alpha=0.05)
    j = judged[KEY]
    assert j["rec"]["matcher_healthy"] and matcher["healthy"]
    assert "paired shortfall" in j["hard"]
    assert j["rec"]["fill_d"] == [-0.7] * 6 and j["rec"]["d_sd_assumed"] == pt.FILL_D_SD_FLOOR


def test_healthy_matcher_honest_row_stays() -> None:
    prev, clocks, fills = _healthy_desk()
    prev[KEY], clocks[KEY] = _live(), _clock([0.5, -1.0, 0.8, 0.2, -0.3, 0.6])
    fills[KEY] = _fills([0.45, -1.05, 0.75, 0.15, -0.35, 0.55])
    judged, _ = pt.judge_fills(prev, clocks, fills, now=NOW, alpha=0.05)
    assert judged[KEY]["hard"] is None and judged[KEY]["rec"]["paired"] == "MEASURED"


def test_healthy_matcher_unmatched_row_demotes_unmeasured() -> None:
    prev, clocks, fills = _healthy_desk()
    prev[KEY], clocks[KEY] = _live(), _clock([0.5] * 5)
    fills[KEY] = _fills([0.5] * 5, unmatched=2)           # 40% unmatched
    judged, _ = pt.judge_fills(prev, clocks, fills, now=NOW, alpha=0.05)
    assert judged[KEY]["hard"].startswith("UNMEASURED: 2 of 5 fills match no paper trade")


def test_leave_one_out_a_bad_row_cannot_exempt_itself() -> None:
    # 20 healthy desk fills + this row's 7 fills of which 6 match nothing: the pooled rate is
    # 21/27 = 78% (unhealthy), but the row is judged against the OTHER rows (20/20), so the
    # matcher reads healthy for it and its unmatched fills demote it
    prev, clocks, fills = _healthy_desk(k=4)
    prev[KEY], clocks[KEY] = _live(), _clock([0.5])
    fills[KEY] = _fills([0.5] * 7)
    judged, matcher = pt.judge_fills(prev, clocks, fills, now=NOW, alpha=0.05)
    assert not matcher["healthy"] and matcher["fault"]
    assert judged[KEY]["rec"]["matcher_healthy"] is True
    assert judged[KEY]["hard"].startswith("UNMEASURED: 6 of 7 fills")
    # each OTHER row is judged without itself: 15 + 1 matched of 15 + 7 (unhealthy for it)
    assert judged["OTHER0.carry.asia"]["rec"]["matcher_rate_loo"] == round(16 / 22, 4)


def test_unhealthy_matcher_paired_unmeasured_losing_leg_still_runs() -> None:
    prev = {KEY: _live()}
    clocks = {KEY: _clock([0.5] * 6)}
    judged, matcher = pt.judge_fills(prev, clocks, {KEY: _fills([-0.2] * 6)}, now=NOW,
                                     alpha=0.05)
    assert judged[KEY]["hard"] is None                      # shortfall alone: UNMEASURED
    assert judged[KEY]["rec"]["paired"].startswith("UNMEASURED: matcher unhealthy")
    assert matcher["fault"]
    clocks = {KEY: _clock([0.5] * 9)}
    judged, _ = pt.judge_fills(prev, clocks, {KEY: _fills([-1.0] * 9)}, now=NOW, alpha=0.05)
    assert judged[KEY]["hard"].startswith("losing leg on fill R")


def test_losing_leg_needs_eight_fills() -> None:
    prev, clocks = {KEY: _live()}, {KEY: _clock([0.5] * 7)}
    judged, _ = pt.judge_fills(prev, clocks, {KEY: _fills([-1.0] * 7)}, now=NOW, alpha=0.05)
    assert judged[KEY]["hard"] is None and judged[KEY]["rec"]["fill_z"] is None


# ---------------------------------------------------------------- through step()
def _admitted() -> dict:
    _, state, _ = pt.step({KEY: _clock([])}, {}, now=ADMIT)
    assert state["rows"][KEY]["status"] == "LIVE"
    return state


def test_step_demotes_on_the_losing_leg_and_logs_it() -> None:
    state = _admitted()
    art, state, events = pt.step({KEY: _clock([0.5] * 9)}, state, now=NOW,
                                 fills={KEY: _fills([-1.0] * 9)})
    assert KEY not in art["live"] and state["rows"][KEY]["status"] == "DEMOTED"
    assert "losing leg on fill R" in art["demoted"][KEY]["why"]
    assert state["rows"][KEY]["fill_n"] == 9
    assert art["fill_matcher"]["desk_fills"] == 9
    (ev,) = [e for e in events if e["event"] == "demote"]
    assert ev["fill_n"] == 9 and ev["fill_sigma_assumed"] is not None


def test_step_no_fills_keeps_the_shadow_sprt_and_says_unmeasured() -> None:
    state = _admitted()
    art, state, _ = pt.step({KEY: _clock([0.5, 0.4])}, state, now=NOW)
    assert KEY in art["live"]
    assert state["rows"][KEY]["fill_status"].startswith("UNMEASURED")


def test_step_fills_before_admission_do_not_count() -> None:
    state = _admitted()
    old = _fills([-1.0] * 9, start=ADMIT - timedelta(days=3))
    art, _, _ = pt.step({KEY: _clock([0.5])}, state, now=NOW, fills={KEY: old})
    assert KEY in art["live"]


def test_load_fills_reads_keyed_rows_from_both_ledgers(tmp_path: Path) -> None:
    a, b = tmp_path / "live_ledger.jsonl", tmp_path / "live_ledger_prop.jsonl"
    a.write_text("\n".join(json.dumps(r) for r in [
        {"time": "2026-11-28T00:00:00+00:00", "sleeve": KEY, "r_multiple": 0.4,
         "entry_time": "2026-11-27T22:00:00+00:00"},
        {"time": "2026-11-28T01:00:00+00:00", "sleeve": KEY, "r_multiple": 0.4,
         "r_unreconstructible": True},
        {"time": "2026-11-28T01:00:00+00:00", "sleeve": "other", "r_multiple": 1.0},
    ]) + "\nnot json\n")
    b.write_text(json.dumps({"exit_time_bound": "2026-11-28T02:00:00+00:00", "key": KEY,
                             "entry_time": "1764280800000", "r_multiple": -0.2}) + "\n" +
                 json.dumps({"recorded_at": "2026-11-28T03:00:00+00:00", "key": KEY,
                             "r_multiple": None}) + "\n")
    got = pt.load_fills([KEY], paths=(a, b, tmp_path / "absent.jsonl"))
    assert [f["r"] for f in got[KEY]] == [0.4, -0.2]
    assert got[KEY][0]["entry_time"] == "2026-11-27T22:00:00+00:00"
    assert pt._ts(got[KEY][1]["entry_time"]) == datetime(2025, 11, 27, 22, 0, tzinfo=UTC)
    assert pt.load_fills([], paths=(a,)) == {}


def test_attribution_health_flags_unkeyed_non_gold_e8_closes(tmp_path: Path) -> None:
    p = tmp_path / "live_ledger_prop.jsonl"
    at = (NOW - timedelta(hours=2)).isoformat()
    old = (NOW - timedelta(days=30)).isoformat()
    p.write_text("\n".join(json.dumps(r) for r in [
        {"book": "e8", "symbol": "EURUSD", "key": KEY, "exit_time_bound": at},
        {"book": "e8", "symbol": "AUDCAD", "key": None, "exit_time_bound": at},
        {"book": "e8", "symbol": "XAUUSD", "key": None, "exit_time_bound": at},   # gold lane
        {"book": "e8", "symbol": "GBPUSD", "key": None, "exit_time_bound": old},  # outside
        {"book": "ftmo", "symbol": "EURUSD", "key": None, "exit_time_bound": at},
    ]) + "\n")
    h = pt.attribution_health(p, now=NOW)
    assert (h["e8_non_gold"], h["unattributed"]) == (2, 1) and "AUDCAD" not in h["fault"]
    assert "fault" not in pt.attribution_health(p, now=NOW, window_h=1)
    assert pt.attribution_health(tmp_path / "absent", now=NOW)["status"] == "UNMEASURED"
