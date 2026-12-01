"""E8 closes are attributed to the executor's book row (brain Q53): a non-gold close that no gold
leg explains takes the key and the risk of the executor's matching SENT intent, so the probe tier
can judge a probe on its own fills."""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar

DESK = Path(__file__).resolve().parents[1]
for p in (str(DESK), str(DESK.parents[1])):
    if p not in sys.path:
        sys.path.insert(0, p)

from prop import e8_fills as ef  # noqa: E402

T0 = datetime(2026, 11, 24, 5, 30, tzinfo=UTC)
EURUSD = 101
KEY = "EURUSD.carry.asia"


class _V:
    _by_key: ClassVar[dict[str, int]] = {"EURUSD": EURUSD}

    def __init__(self, positions, balance):
        self._p, self._b = positions, balance

    def positions(self):
        return self._p

    def account(self):
        return {"balance": self._b, "equity": self._b}


def _sent(key=KEY, side="buy", lot=0.5, ref=1.0800, risk=200.0, sym="EURUSD",
          at="2026-11-24T05:01:00+00:00", status="SENT"):
    return json.dumps({"at": at, "sent_at": at, "status": status, "key": key, "symbol": sym,
                       "side": side, "lot": lot, "entry_ref": ref, "stop": ref - 0.004,
                       "risk_usd": risk})


def _kw(tmp_path: Path, *sleeve_rows: str) -> dict:
    (tmp_path / "gold.jsonl").write_text("", encoding="utf-8")
    (tmp_path / ef.SLEEVE_INTENTS_NAME).write_text("\n".join(sleeve_rows) + "\n",
                                                    encoding="utf-8")
    return {"state": tmp_path / "s.json", "ledger": tmp_path / "l.jsonl",
            "intents": tmp_path / "gold.jsonl"}


POS = {"id": 90, "side": "buy", "qty": 0.5, "avgPrice": 1.0801, "openDate": "x",
       "tradableInstrumentId": EURUSD}


def _close(kw: dict) -> list[dict]:
    for k, (pos, bal) in enumerate([([POS], 100_000.0), ([], 100_100.0), ([], 100_100.0)]):
        ef.observe(_V(pos, bal), now=T0 + timedelta(minutes=5 * k), **kw)
    return [json.loads(x) for x in kw["ledger"].read_text().splitlines()]


def test_a_sleeve_close_carries_its_key_and_r(tmp_path: Path) -> None:
    (row,) = _close(_kw(tmp_path, _sent()))
    assert row["key"] == KEY and row["lane"] == "e8_sleeve"
    assert row["risk_quote"] == 200.0 and row["r_multiple"] == 0.5
    assert row["risk_status"].startswith("MEASURED: matched SENT sleeve intent")
    assert "risk_usd at send" in row["r_basis"]


def test_no_match_stays_unmeasured(tmp_path: Path) -> None:
    for rows in ([_sent(lot=0.4)], [_sent(sym="GBPUSD")], [_sent(side="sell")],
                 [_sent(status="WOULD_SEND")], [_sent(at="2026-11-23T05:01:00+00:00")],
                 [_sent(risk=0.0)]):
        d = tmp_path / str(abs(hash(rows[0])))
        d.mkdir()
        (row,) = _close(_kw(d, *rows))
        assert row["key"] is None and row["r_multiple"] is None, rows


def test_two_equally_near_legs_are_never_guessed(tmp_path: Path) -> None:
    (row,) = _close(_kw(tmp_path, _sent(key="A.x.asia", ref=1.0799),
                        _sent(key="B.x.asia", ref=1.0803)))
    assert row["key"] is None and row["r_multiple"] is None


def test_nearest_leg_wins(tmp_path: Path) -> None:
    (row,) = _close(_kw(tmp_path, _sent(key="A.x.asia", ref=1.0800),
                        _sent(key="B.x.asia", ref=1.0900)))
    assert row["key"] == "A.x.asia"


def test_the_probe_tier_reads_the_attributed_close(tmp_path: Path) -> None:
    import research.probe_tier as pt
    kw = _kw(tmp_path, _sent())
    _close(kw)
    got = pt.load_fills([KEY], paths=(kw["ledger"],))
    assert [f["r"] for f in got[KEY]] == [0.5]
    assert got[KEY][0]["time"]


def test_the_executor_stamps_the_book_key_on_its_intents() -> None:
    src = (DESK / "prop" / "e8_executor.py").read_text(encoding="utf-8")
    assert 'row["key"] = cert_id or None' in src
