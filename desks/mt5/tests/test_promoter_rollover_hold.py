"""The rollover-hour gate (6h pass R11, 2026-12-01): a candidate filling at broker hour 00/01 is
held UNMEASURED until a tick-tape re-price of its own entries says >= 0R; never KILL."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[1]
for _p in (str(DESK), str(DESK / "research"), str(DESK.parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import promoter  # noqa: E402

from research import fill_proven  # noqa: E402
from research import universe_policy as up  # noqa: E402


@pytest.fixture(autouse=True)
def registry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    p = tmp_path / "universe.json"
    p.write_text(json.dumps({"EURCHF": {"asset_class": "forex_cross"},
                             "EURUSD": {"asset_class": "forex_major"}}), "utf-8")
    monkeypatch.setattr(up, "UNIVERSE", p)


def _row(basis: str, **kw: object) -> dict:
    return {"spread_basis": basis, **kw}


def test_parity_with_fill_proven() -> None:
    assert frozenset(fill_proven.ROLLOVER_HOURS) == promoter.ROLLOVER_HOURS_BROKER


@pytest.mark.parametrize("basis", ["fill_hour_00", "fill_hour_01"])
def test_a_rollover_fill_hour_is_held_until_tick_repriced(basis: str) -> None:
    held = promoter.promotion_hold(_row(basis), spec={"x": 1}, drift=False, symbol="EURCHF")
    assert held and held[0] == promoter.HELD_ROLLOVER and "tick-tape" in held[1]
    neg = promoter.promotion_hold(_row(basis, tick_priced_mean_r=-0.01), spec={"x": 1},
                                  drift=False, symbol="EURCHF")
    assert neg and neg[0] == promoter.HELD_ROLLOVER and "-0.010R" in neg[1]
    # Audit ruling 4 (amended): a positive mean alone no longer unlocks; n >= 20 and t >= 2.5
    weak = promoter.promotion_hold(_row(basis, tick_priced_mean_r=0.12, tick_priced_n=40,
                                        tick_priced_t=1.9), spec={"x": 1}, drift=False,
                                   symbol="EURCHF")
    assert weak and weak[0] == promoter.HELD_ROLLOVER and "t=1.90" in weak[1]
    assert promoter.promotion_hold(_row(basis, tick_priced_mean_r=0.12, tick_priced_n=40,
                                        tick_priced_t=2.6), spec={"x": 1},
                                   drift=False, symbol="EURCHF") is None
    for odd in ("x", float("nan"), float("inf"), float("-inf"), None):
        bad = promoter.promotion_hold(_row(basis, tick_priced_mean_r=odd), spec={"x": 1},
                                      drift=False, symbol="EURCHF")
        assert bad and bad[0] == promoter.HELD_ROLLOVER, odd
    nan_json = json.loads(f'{{"spread_basis": "{basis}", "tick_priced_mean_r": NaN}}')
    assert promoter.promotion_hold(nan_json, spec={"x": 1}, drift=False, symbol="EURCHF")


@pytest.mark.parametrize("basis", ["fill_hour_02", "fill_hour_23", "fill_hour"])
def test_other_hours_are_untouched(basis: str) -> None:
    kw = {"fill_hours": [2, 23]} if basis == "fill_hour" else {}
    assert promoter.promotion_hold(_row(basis, **kw), spec={"x": 1}, drift=False,
                                   symbol="EURUSD") is None


def test_a_bare_fill_hour_basis_without_hours_is_held() -> None:
    held = promoter.promotion_hold(_row("fill_hour"), spec={"x": 1}, drift=False,
                                   symbol="EURUSD")
    assert held and held[0] == promoter.HELD_ROLLOVER and "names no fill hour" in held[1]


def test_a_revived_null_certificate_join_cannot_skip_it() -> None:
    """The revived-null restore Audit allowed (a current certificate, no drift) passes the
    revival gate; the rollover gate still holds it."""
    row = _row("fill_hour_01", certificate_at_revival=None)
    held = promoter.promotion_hold(row, spec={"gate_spec": {}}, drift=False, symbol="EURCHF")
    assert held and held[0] == promoter.HELD_ROLLOVER
