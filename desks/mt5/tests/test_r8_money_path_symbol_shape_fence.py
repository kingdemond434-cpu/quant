"""R8 fence (rootcause 11-27): the money path asks ONE accessor what a symbol is.

`research/universe_policy.py` owns every symbol-shape rule (class from the broker's registry,
FX legs only for what the registry calls FX, the fail-closed exotic fallback). The two money-path
organs that carried private rules -- `mt5desk/live_policy.py` (an ISO-leg exotic classifier) and
`prop/e8_book.py` (`len(sym) == 6` and `sym[3:]` as "the quote currency") -- now call it. This
test fails the suite when a symbol-shape rule reappears in either file."""
from __future__ import annotations

import re
import sys
from pathlib import Path

DESK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DESK))
sys.path.insert(0, str(DESK / "research"))

FENCED = (DESK / "mt5desk" / "live_policy.py", DESK / "prop" / "e8_book.py")
SHAPE = (
    re.compile(r"len\([^)]*sym[^)]*\)\s*==\s*6"),          # six letters means a pair
    re.compile(r"sym.*\[\s*(:\s*3|3\s*:\s*6?)\s*\]"),     # sym[:3] / sym[3:] / r["symbol"][3:]
    re.compile(r"\b_?ISO_FX\s*="),                          # a private currency list
    re.compile(r"\b_?MAJORS\s*=\s*frozenset"),
)


def _code(path: Path) -> list[tuple[int, str]]:
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = line.split("#", 1)[0]
        if stripped.strip():
            out.append((i, stripped))
    return out


def test_no_symbol_shape_rule_in_the_money_path_organs() -> None:
    hits = [f"{p.name}:{i}: {line.strip()}" for p in FENCED for i, line in _code(p)
            if any(rx.search(line) for rx in SHAPE)]
    assert not hits, "symbol-shape rule outside the R8 accessor:\n" + "\n".join(hits)


def test_the_fence_bites() -> None:
    for bad in ('if len(sym) == 6 and leg in (sym[:3], sym[3:]):',
                '(r["family"], r["symbol"][3:]) for r in chosen',
                '_ISO_FX = _MAJORS | frozenset({"SEK"})'):
        assert any(rx.search(bad) for rx in SHAPE), bad


def test_accessor_splits_only_what_the_registry_calls_fx() -> None:
    import universe_policy as up
    assert up.fx_legs("USDJPY") == ("USD", "JPY")
    assert up.fx_legs("XAUUSD") is None                   # Commodities in the registry
    assert up.fx_legs("NOTREAL") is None
    assert "USDNOK" in up.MAYBE_EXOTIC and "EURUSD" not in up.MAYBE_EXOTIC
    assert "XAUUSD" not in up.MAYBE_EXOTIC and "XTIUSD" not in up.MAYBE_EXOTIC


def test_live_policy_fallback_is_the_accessors() -> None:
    import universe_policy as up
    from mt5desk import live_policy
    assert live_policy._MAYBE_EXOTIC is up.MAYBE_EXOTIC or \
        type(live_policy._MAYBE_EXOTIC).__name__ == "_MaybeExotic"


def test_unimportable_accessor_admits_nothing(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """MF1: an ImportError of the accessor must not raise at import (decision_core would then
    return the LIVE rows unfiltered); the policy loads and refuses every row."""
    import importlib

    from mt5desk import live_policy

    import research
    monkeypatch.delattr(research, "universe_policy", raising=False)
    monkeypatch.setitem(sys.modules, "research.universe_policy", None)
    monkeypatch.setitem(sys.modules, "universe_policy", None)
    try:
        mod = importlib.reload(live_policy)
        assert mod.ACCESSOR_ERROR
        keep, refused = mod.admit([{"symbol": "XAUUSD", "name": "g", "timeframe": "H1"},
                                   {"symbol": "EURUSD", "name": "e"}])
        assert keep == [] and len(refused) == 2
        assert all("accessor" in why for _, why in refused)
    finally:
        monkeypatch.undo()
        importlib.reload(live_policy)
    assert live_policy.ACCESSOR_ERROR == ""


def test_unreadable_registry_keeps_the_jpy_block(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """MF2: with the registry unreadable the split falls back to the ISO-leg test, so the JPY
    cap still applies to yen pairs and an index or metal ticker still never joins a block."""
    import universe_policy as up
    from prop import e8_book
    monkeypatch.setattr(up, "registry_readable", lambda: False)
    assert up.fx_legs("USDJPY") == ("USD", "JPY")
    assert up.fx_legs("AUDJPY") == ("AUD", "JPY")
    assert up.fx_legs("XAUUSD") is None and up.fx_legs("US30JP") is None
    assert e8_book.block_of("USDJPY") == "JPY" and e8_book.block_of("XAUUSD") is None


def test_no_accessor_no_e8_book(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """MF2: if the accessor cannot be imported at all, E8 select chooses nothing and names why."""
    from prop import e8_book
    monkeypatch.setattr(e8_book, "_accessor_fx_legs", lambda: None)
    rows = [{"key": "k1", "symbol": "USDJPY", "family": "f", "ev": 0.2, "params": {}},
            {"key": "k2", "symbol": "XAUUSD", "family": "g", "ev": 0.3, "params": {}}]
    doc = e8_book.select(None, rows=rows)
    assert doc["n_selected"] == 0
    assert doc["n_blocked_by_venue"] == 2
