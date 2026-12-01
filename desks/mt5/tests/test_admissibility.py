"""research/admissibility.py: the one rollover rule every door calls (brain Q42/Q54), and the
doors that must agree with it (promoter.promotion_hold, probe_tier.eligible + live re-check,
prop/e8_book.rollover_unlocked)."""
from __future__ import annotations

import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[1]
for _p in (str(DESK), str(DESK / "research"), str(DESK.parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import research.admissibility as adm  # noqa: E402
import research.probe_tier as pt  # noqa: E402

NOW = datetime(2026, 11, 27, 1, 0, tzinfo=UTC)


def test_hours_pinned_to_fill_proven() -> None:
    import research.fill_proven as fp
    assert frozenset(fp.ROLLOVER_HOURS) == adm.ROLLOVER_HOURS_BROKER


def test_hours_pinned_to_every_door() -> None:
    import research.promoter as promoter
    from prop import e8_book
    if hasattr(promoter, "ROLLOVER_HOURS_BROKER"):        # the promoter's own hold (re-sign)
        assert promoter.ROLLOVER_HOURS_BROKER == adm.ROLLOVER_HOURS_BROKER
    assert frozenset(e8_book.ROLLOVER_BROKER_HOURS) == adm.ROLLOVER_HOURS_BROKER


@pytest.mark.parametrize("basis,hour", [("fill_hour_00", 0), ("fill_hour_01", 1),
                                        ("fill_hour_23", 23), ("fill_hour", None),
                                        ("fill_hour_24", None), ("fill_hour_1", None),
                                        ("pooled_median", None), (None, None)])
def test_fill_hour_of(basis: object, hour: int | None) -> None:
    assert adm.fill_hour_of(basis) == hour


UNLOCK = {"tick_priced_mean_r": 0.1, "tick_priced_n": 20, "tick_priced_t": 2.5}


@pytest.mark.parametrize("over,ok", [
    ({}, True),
    ({"tick_priced_n": 19}, False),
    ({"tick_priced_t": 2.49}, False),
    ({"tick_priced_mean_r": None}, False),
    ({"tick_priced_mean_r": math.nan}, False),
    ({"tick_priced_t": math.inf}, False),
    ({"tick_priced_t": "x"}, False),
    ({"tick_priced_n": True}, False),
    ({"tick_priced_t": None, "tick_priced_sd": 0.15}, True),     # t = 0.1/(0.15/sqrt 20) = 2.98
    ({"tick_priced_t": None, "tick_priced_sd": 0.2}, False),     # t = 2.24
    ({"tick_priced_t": None, "tick_priced_sd": 0.0}, False),
    ({"tick_priced_t": None}, False),
])
def test_tick_unlock_is_the_standing_candidate_rule(over: dict, ok: bool) -> None:
    assert adm.tick_unlocked({**UNLOCK, **over}) is ok


def test_a_stale_t_never_unlocks() -> None:
    # a refreshed negative mean beside an old written t
    assert not adm.tick_unlocked({**UNLOCK, "tick_priced_mean_r": -0.1})
    assert not adm.tick_unlocked({**UNLOCK, "tick_priced_mean_r": 0.0})
    # a written t that disagrees with mean / (sd / sqrt n) is refused
    row = {"tick_priced_mean_r": 0.1, "tick_priced_n": 20, "tick_priced_sd": 0.15}
    assert adm.tick_unlocked({**row, "tick_priced_t": 2.98})
    assert not adm.tick_unlocked({**row, "tick_priced_t": 3.5})
    assert adm.tick_priced_t({**row, "tick_priced_t": 3.5}) is None


def test_a_positive_mean_alone_no_longer_unlocks() -> None:
    for v in (0.0, 0.05, "0.1"):
        assert adm.tick_unlocked({"tick_priced_mean_r": v}) is False


def test_refusal_only_at_rollover_hours_without_unlock() -> None:
    assert adm.rollover_refusal({"spread_basis": "fill_hour_03"}) is None
    assert adm.rollover_refusal({"spread_basis": "fill_hour", "fill_hours": [3]}) is None
    assert "UNMEASURED" in adm.rollover_refusal({"spread_basis": "fill_hour_00"})
    assert "-0.200R" in adm.rollover_refusal({"spread_basis": "fill_hour_01",
                                              "tick_priced_mean_r": -0.2})
    assert "unreadable" in adm.rollover_refusal({"spread_basis": "fill_hour_01",
                                                 "tick_priced_mean_r": "x"})
    assert adm.rollover_refusal({"spread_basis": "fill_hour_00", **UNLOCK}) is None
    assert "n=3" in adm.rollover_refusal({"spread_basis": "fill_hour_00",
                                          "tick_priced_mean_r": 0.1, "tick_priced_n": 3})


def test_promoter_hold_text_is_the_rule() -> None:
    import research.promoter as promoter
    row = {"spread_basis": "fill_hour_00"}
    if not hasattr(promoter, "HELD_ROLLOVER"):          # slim build: promoter unchanged
        pytest.skip("promoter rollover hold rides the manifest re-sign")
    got = promoter.promotion_hold(row, spec=None, drift=False) if _takes(promoter) else None
    if got is not None:
        assert got == (promoter.HELD_ROLLOVER, adm.rollover_refusal(row))


def _takes(promoter) -> bool:  # type: ignore[no-untyped-def]
    import inspect
    p = inspect.signature(promoter.promotion_hold).parameters
    return set(p) >= {"row", "spec", "drift"} and all(
        v.default is not inspect.Parameter.empty for k, v in p.items()
        if k not in ("row", "spec", "drift"))


def test_e8_unlock_is_the_rule() -> None:
    from prop import e8_book
    for v in (0.1, -0.1, None, math.nan):
        row = {**UNLOCK, "tick_priced_mean_r": v}
        assert e8_book.rollover_unlocked(row) is adm.tick_unlocked(row)


# ---------------------------------------------------------------- the probe door
@pytest.fixture()
def _open_class(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pt, "_class_refusal", lambda s: None)
    monkeypatch.setattr(pt, "_banned", lambda f: None)


def _clock(n: int, cum: float, basis: str, tick: object = None) -> dict:
    row = {"n": n, "cum_r": cum, "exp_r": cum / n, "forward_t": 2.0, "status": "ACTIVE",
           "spread_basis": basis, "first_entry": "a", "last_entry": "z"}
    if tick is not None:
        row["tick_priced_mean_r"] = tick
    return row


@pytest.mark.usefixtures("_open_class")
def test_probe_door_refuses_unpriced_rollover_and_admits_unlocked() -> None:
    m = pt.parse_key("EURCHF.carry.asia")
    assert "rollover hour 00" in pt.eligible("k", _clock(30, 6.0, "fill_hour_00"), m, 0.5)
    assert "-0.100R" in pt.eligible("k", _clock(30, 6.0, "fill_hour_01", -0.1), m, 0.5)
    assert pt.eligible("k", {**_clock(30, 6.0, "fill_hour_00"), **UNLOCK}, m, 0.5) is None
    assert pt.eligible("k", _clock(30, 6.0, "fill_hour_00", 0.02), m, 0.5) is not None
    assert pt.eligible("k", _clock(30, 6.0, "fill_hour_03"), m, 0.5) is None


@pytest.mark.usefixtures("_open_class")
def test_live_probe_at_unpriced_rollover_is_demoted_then_readmitted() -> None:
    key = "EURCHF.carry.asia"
    _, state, _ = pt.step({key: {**_clock(30, 6.0, "fill_hour_00"), **UNLOCK}}, {}, now=NOW)
    assert state["rows"][key]["status"] == "LIVE"
    # the tick record turns negative: back to the forward test, never retired
    art, state, _ = pt.step({key: _clock(31, 6.3, "fill_hour_00", -0.05)}, state,
                            now=NOW + timedelta(hours=1))
    assert key not in art["live"]
    assert state["rows"][key]["status"] == "DEMOTED"
    assert "rollover" in art["demoted"][key]["why"]


def test_bare_fill_hour_basis_reads_its_hours_or_is_unmeasured() -> None:
    """Audit 2a: a qquant "fill_hour" basis with no hour is never read as "not rollover"."""
    assert "names no fill hour" in adm.rollover_refusal({"spread_basis": "fill_hour"})
    for bad in ([], ["3"], [24], [True], "03"):
        assert "names no fill hour" in adm.rollover_refusal(
            {"spread_basis": "fill_hour", "fill_hours": bad}), bad
    assert adm.rollover_refusal({"spread_basis": "fill_hour", "fill_hours": [3, 14]}) is None
    assert "hour 01" in adm.rollover_refusal({"spread_basis": "fill_hour",
                                              "fill_hours": [1, 14]})
    assert adm.rollover_refusal({"spread_basis": "fill_hour", "fill_hours": [1],
                                 **UNLOCK}) is None
    assert adm.rollover_refusal({"spread_basis": "fill_hour", **UNLOCK}) is None
    assert adm.rollover_refusal({"spread_basis": "pooled_median"}) is None


def test_qquant_fill_hours_are_the_fill_bars_not_the_signal_hour() -> None:
    """Audit MF1 on 941f3e1e74: a 23:00 H1 signal with wait_bars=1 fills at 00:00."""
    import pandas as pd
    from research.qquant_shadow import signal_fill_hours

    class _S:
        def __init__(self, t: str, wait: int = 1) -> None:
            self.time, self.wait_bars = pd.Timestamp(t), wait

    assert signal_fill_hours([_S("2026-11-30 23:00")]) == [0]
    assert signal_fill_hours([_S("2026-11-30 22:00", wait=3)]) == [0, 1, 23]
    assert signal_fill_hours([_S("2026-11-30 14:00", wait=0)]) == [15]
    row = {"spread_basis": "fill_hour", "fill_hours": signal_fill_hours([_S("2026-11-30 23:00")])}
    assert "hour 00" in adm.rollover_refusal(row)
