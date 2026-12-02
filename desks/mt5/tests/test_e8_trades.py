"""E8_TRADES.json: the public E8 trade ledger pairs fills, prices them, and leaks no id.

Fake venue only: no credentials, no network. The gold case is the real 12-02 asia trade's
shape (0.15 lot buy-stop fill at 3610.69, OCO sell leg cancelled)."""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prop import e8_guard, e8_trades

XAU, EURGBP = 501, 777
T0 = int(datetime(2026, 12, 2, 5, 21, tzinfo=UTC).timestamp() * 1000)
NOW = datetime(2026, 12, 2, 9, 30, tzinfo=UTC)
SECRET_IDS = {"9123456781", "9123456782", "9123456783", "88880001", "88880002", "88880003"}


class FakeFrame(list):
    def to_dict(self, _how: str) -> list[dict[str, Any]]:
        return list(self)


class FakeApi:
    def __init__(self, hist: list[dict[str, Any]]) -> None:
        self.hist = hist
        self.calls: list[tuple] = []

    def get_all_orders(self, **kw: Any) -> FakeFrame:
        self.calls.append(("get_all_orders", kw))
        return FakeFrame(self.hist)


class FakeVenue:
    def __init__(self, hist: list[dict[str, Any]], positions: list[dict[str, Any]],
                 quotes: dict[str, tuple[float, float]]) -> None:
        self._api = FakeApi(hist)
        self._by_key = {"XAUUSD": XAU, "EURGBP": EURGBP}
        self._positions = positions
        self._quotes = quotes
        self.writes = 0

    def positions(self) -> list[dict[str, Any]]:
        return list(self._positions)

    def account(self) -> dict[str, float]:
        return {"balance": 100_000.0, "equity": 100_216.90, "open_pnl": 216.90}

    def details(self, symbol: str) -> dict[str, Any]:
        return {"XAUUSD": {"contractSize": 100}, "EURGBP": {"contractSize": 100_000}}[symbol]

    def quote(self, symbol: str) -> tuple[float, float]:
        if symbol not in self._quotes:
            raise KeyError(symbol)
        return self._quotes[symbol]

    # Any write is a defect in a read-only reporter.
    def place(self, *a: Any, **k: Any) -> None:
        self.writes += 1

    def cancel(self, *a: Any, **k: Any) -> None:
        self.writes += 1

    def close(self, *a: Any, **k: Any) -> None:
        self.writes += 1


def _o(oid: str, pid: str | None, iid: int, side: str, qty: float, px: float | None, *,
       status: str = "Filled", is_open: bool = True, at: int = T0,
       sl: float | None = None) -> dict[str, Any]:
    return {"stopLoss": sl, "stopLossType": "absolute",
            "id": int(oid), "positionId": int(pid) if pid else 0, "tradableInstrumentId": iid,
            "side": side, "qty": qty, "avgPrice": px, "status": status, "isOpen": is_open,
            "createdDate": at, "lastModified": at, "accountId": 88880099,
            "routeId": 4242, "stopPrice": 3570.78}


def _book() -> FakeVenue:
    hist = [
        # 12-02 gold asia: long 0.15 still open, OCO sell leg cancelled.
        _o("9123456781", "88880001", XAU, "buy", 0.15, 3610.69),
        _o("9123456782", None, XAU, "sell", 0.15, None, status="Cancelled"),
        # A closed EURGBP short from the same day: 1.0 lot, 0.8500 -> 0.8480 (GBP quote).
        _o("9123456783", "88880002", EURGBP, "sell", 1.0, 0.8500, at=T0 - 3_600_000, sl=0.8520),
        _o("9123456784", "88880002", EURGBP, "buy", 1.0, 0.8480, is_open=False, at=T0),
        # A close whose opening fill is older than the lookback: no entry, never published.
        _o("9123456785", "88880003", XAU, "sell", 0.10, 3600.0, is_open=False),
    ]
    return FakeVenue(hist, positions=[{"id": 88880001, "tradableInstrumentId": XAU}],
                     quotes={"XAUUSD": (3625.15, 3625.45), "GBPUSD": (1.2700, 1.2702)})


def _gs() -> dict[str, Any]:
    return {"day": e8_guard.server_day(NOW), "day_start": 100_000.0}


def test_pairs_prices_and_summarises() -> None:
    v = _book()
    doc = e8_trades.build(v, now=NOW, guard_state=_gs())
    assert doc["status"] == "OK"
    assert v._api.calls == [("get_all_orders", {"history": True, "lookback_period": "7D"})]
    by_sym = {t["symbol"]: t for t in doc["trades"]}
    assert set(by_sym) == {"XAUUSD", "EURGBP"}
    gold = by_sym["XAUUSD"]
    assert gold["status"] == "OPEN" and gold["side"] == "buy" and gold["volume"] == 0.15
    assert gold["entry"] == 3610.69 and gold["exit"] is None
    assert gold["profit"] == round((3625.15 - 3610.69) * 100 * 0.15, 2)
    assert gold["profit_basis"].startswith("unrealised")
    eg = by_sym["EURGBP"]
    assert eg["status"] == "CLOSED" and eg["entry"] == 0.85 and eg["exit"] == 0.848
    # 0.0020 x 100,000 GBP = 200 GBP, converted at the venue's GBPUSD mid.
    assert abs(eg["profit"] - 200 * 1.2701) < 0.02
    assert eg["r"] == 1.0 and eg["outcome"] == "win"
    assert gold["r"] is None and gold["outcome"] is None
    assert eg["opened_utc"] == "2026-12-02T04:21:00Z" and eg["closed_utc"] == "2026-12-02T05:21:00Z"
    day = doc["day"]
    assert day["trades"] == 2 and day["closed"] == 1 and day["open"] == 1
    assert day["day_pnl"] == 216.9 and day["realised"] == eg["profit"]
    assert v.writes == 0


def test_no_identifier_reaches_the_file(tmp_path: Path) -> None:
    doc = e8_trades.build(_book(), now=NOW, guard_state=_gs())
    out = tmp_path / "E8_TRADES.json"
    e8_trades.write(doc, out)
    text = out.read_text(encoding="utf-8")
    for s in SECRET_IDS | {"88880099", "4242", str(XAU), str(EURGBP)}:
        assert s not in text, s
    for t in json.loads(text)["trades"]:
        assert set(t) == set(e8_trades.TRADE_KEYS)
    lowered = text.lower()
    for word in ("login", "server", "account", "ticket", "positionid", "orderid", "\"id\""):
        assert word not in lowered.replace("account equity", ""), word


def test_day_pnl_is_unmeasured_without_todays_anchor() -> None:
    doc = e8_trades.build(_book(), now=NOW, guard_state={"day": "2026-11-30", "day_start": 1.0})
    assert doc["day"]["day_pnl"] is None and doc["day"]["day_pnl_why"].startswith("UNMEASURED")


def test_unreadable_history_is_unmeasured_not_empty() -> None:
    v = _book()

    def boom(**_: Any) -> None:
        raise ConnectionError("down")

    v._api.get_all_orders = boom  # type: ignore[method-assign]
    doc = e8_trades.build(v, now=NOW, guard_state=_gs())
    assert doc["status"] == "UNMEASURED" and doc["day"] is None and doc["trades"] == []


def test_unconvertible_profit_is_named_not_zero() -> None:
    v = _book()
    v._quotes.pop("GBPUSD")
    doc = e8_trades.build(v, now=NOW, guard_state=_gs())
    eg = next(t for t in doc["trades"] if t["symbol"] == "EURGBP")
    assert eg["profit"] is None and eg["profit_basis"].startswith("UNMEASURED")
    assert doc["day"]["realised_unpriced"] == 1


MONEY_WORDS = ("profit", "usd", "pnl", "realised", "equity", "balance", "volume", "lot", "qty",
               "risk", "basis")


def test_public_file_carries_no_money_and_no_size(tmp_path: Path) -> None:
    doc = e8_trades.build(_book(), now=NOW, guard_state=_gs())
    pub = e8_trades.public_doc(doc)
    out = tmp_path / "E8_TRADES_PUBLIC.json"
    assert e8_trades.write(pub, out)
    text = out.read_text(encoding="utf-8")
    got = json.loads(text)

    def keys(o: Any) -> set[str]:
        if isinstance(o, dict):
            return set(o) | set().union(*(keys(v) for v in o.values()))
        if isinstance(o, list):
            return set().union(*(keys(v) for v in o)) if o else set()
        return set()

    for k in keys(got):
        assert not any(w in k.lower() for w in MONEY_WORDS), k
    for t in got["trades"]:
        assert set(t) == set(e8_trades.PUBLIC_TRADE_KEYS)
    assert set(got["day"]) == set(e8_trades.PUBLIC_DAY_KEYS)
    # Neither the USD figures nor the lot sizes appear as values either.
    for t in doc["trades"]:
        if t["profit"] is not None:
            assert str(t["profit"]) not in text
    assert "216.9" not in text and "0.15," not in text and "100216" not in text
    for s in SECRET_IDS | {str(XAU), str(EURGBP)}:
        assert s not in text, s
    eg = next(t for t in got["trades"] if t["symbol"] == "EURGBP")
    assert eg["r"] == 1.0 and eg["outcome"] == "win" and eg["entry"] == 0.85


def test_refused_replace_keeps_the_previous_whole_file(tmp_path: Path, monkeypatch: Any) -> None:
    out = tmp_path / "E8_TRADES_PUBLIC.json"
    assert e8_trades.write({"status": "OK", "n": 1}, out)

    def refuse(*_: Any) -> None:
        raise PermissionError(5, "Access is denied")

    monkeypatch.setattr(e8_trades.os, "replace", refuse)
    assert e8_trades.write({"status": "OK", "n": 2}, out) is False
    assert json.loads(out.read_text(encoding="utf-8")) == {"status": "OK", "n": 1}
    assert [p.name for p in tmp_path.iterdir()] == [out.name]


def test_no_stop_gives_outcome_without_r() -> None:
    v = _book()
    for h in v._api.hist:
        h["stopLoss"] = None
    doc = e8_trades.build(v, now=NOW, guard_state=_gs())
    eg = next(t for t in doc["trades"] if t["symbol"] == "EURGBP")
    assert eg["r"] is None and eg["r_why"].startswith("UNMEASURED") and eg["outcome"] == "win"
