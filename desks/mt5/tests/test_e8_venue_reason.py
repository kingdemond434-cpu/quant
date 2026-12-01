"""A venue that will not connect leaves its reason on disk (E8-Executor and E8-Gold exited 1 on
2026-11-29 with nothing that said why), labelled market-open or market-closed, still exit 1."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

_DESK = Path(__file__).resolve().parents[1]
for _p in (str(_DESK), str(_DESK / "research"), str(_DESK.parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from prop import e8_executor as ex  # noqa: E402
from prop import e8_gold as eg  # noqa: E402
from prop import tradelocker_venue as tl  # noqa: E402


@pytest.mark.parametrize(("when", "closed"), [
    (datetime(2026, 11, 27, 20, 59, tzinfo=UTC), False),   # Friday before the close
    (datetime(2026, 11, 27, 21, 0, tzinfo=UTC), True),     # Friday close
    (datetime(2026, 11, 28, 12, 0, tzinfo=UTC), True),     # Saturday
    (datetime(2026, 11, 29, 8, 45, tzinfo=UTC), True),     # Sunday morning (the 11-29 fault)
    (datetime(2026, 11, 29, 22, 0, tzinfo=UTC), False),    # Sunday reopen
    (datetime(2026, 11, 30, 4, 0, tzinfo=UTC), False),     # Monday Asia
])
def test_fx_week_closed(when: datetime, closed: bool) -> None:
    assert ex.fx_week_closed(when) is closed


def test_reason_is_the_venue_refusal_or_only_a_type_name() -> None:
    assert ex.venue_reason(tl.VenueError("TradeLocker login failed (HTTPError)")) == \
        "TradeLocker login failed (HTTPError)"
    assert ex.venue_reason(RuntimeError("password=hunter2")) == "RuntimeError"


def test_executor_writes_why_before_exiting_1(tmp_path: Path,
                                             monkeypatch: pytest.MonkeyPatch) -> None:
    out = tmp_path / "E8_EXEC.json"
    monkeypatch.setattr(ex, "OUT", out)
    monkeypatch.setattr(ex, "ARMED_MARKER", tmp_path / "absent")

    class Down:
        def connect(self) -> None:
            raise tl.VenueError("TradeLocker login failed (HTTPError)")

    monkeypatch.setattr(tl, "TradeLockerVenue", Down)
    assert ex.main(["--enable-certified-entries"]) == 1
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert doc["status"] == "VENUE_UNAVAILABLE"
    assert doc["why"] == "TradeLocker login failed (HTTPError)"
    assert doc["class"] in ("VENUE_DOWN_MARKET_CLOSED", "VENUE_DOWN_MARKET_OPEN")
    assert doc["market_closed"] is (doc["class"] == "VENUE_DOWN_MARKET_CLOSED")
    assert "venue_ok_at" not in doc


def test_gold_failed_pass_carries_the_detail(tmp_path: Path,
                                             monkeypatch: pytest.MonkeyPatch) -> None:
    out = tmp_path / "E8_GOLD.json"
    monkeypatch.setattr(eg, "OUT", out)
    monkeypatch.setattr(eg.e8_evidence, "write_heartbeat", lambda *a, **k: {"host": "h"})
    monkeypatch.setattr(eg.e8_evidence, "bind_account", lambda *a, **k: None)
    eg._failed_pass("VENUE_UNAVAILABLE", armed=True, why="TradeLocker login failed (HTTPError)")
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert doc["status"] == "VENUE_UNAVAILABLE" and doc["detail"].startswith("TradeLocker")
    assert isinstance(doc["market_closed"], bool)
    assert "venue_ok_at" not in doc


# ---------------------------------------------- the contract (Audit MF1 on 40d104dd60)
def _contract(root: Path):  # type: ignore[no-untyped-def]
    ops = str(Path(__file__).resolve().parents[3] / "ops")
    if ops not in sys.path:
        sys.path.insert(0, ops)
    import organ_contract as oc

    return oc


@pytest.mark.parametrize("rel", ["desks/mt5/reports/E8_EXEC.json",
                                 "desks/mt5/reports/E8_GOLD.json"])
def test_a_fresh_market_open_venue_failure_reads_failing(tmp_path: Path, rel: str,
                                                         monkeypatch: pytest.MonkeyPatch) -> None:
    oc = _contract(tmp_path)
    assert oc.INTERNAL_STAMPS[rel] == "venue_ok_at"
    p = tmp_path / rel
    p.parent.mkdir(parents=True)
    now = datetime(2026, 11, 30, 9, 0, tzinfo=UTC)           # Monday, market open
    p.write_text(json.dumps({"at": now.isoformat(), "status": "VENUE_UNAVAILABLE",
                             "class": "VENUE_DOWN_MARKET_OPEN"}), encoding="utf-8")
    assert oc.artifact_age_min(rel, now, root=tmp_path) is None   # fresh file, no stamp
    monkeypatch.setattr(oc, "ROOT", tmp_path)
    monkeypatch.setattr(oc, "CONTRACTS", {"E8": (rel, 15, "x")})
    row = oc.check()["rows"][0]
    assert row["verdict"] == "STALE" and "venue_ok_at" in row["why"]
    # an outage after a good pass keeps the last good stamp: it ages into STALE
    p.write_text(json.dumps({"status": "VENUE_UNAVAILABLE",
                             "venue_ok_at": "2026-11-30T08:00:00+00:00"}), encoding="utf-8")
    assert oc.artifact_age_min(rel, now, root=tmp_path) == pytest.approx(60.0)
    # a healthy pass is fresh
    p.write_text(json.dumps({"status": "OK", "venue_ok_at": now.isoformat()}), encoding="utf-8")
    assert oc.artifact_age_min(rel, now, root=tmp_path) == pytest.approx(0.0)


def test_executor_stamps_only_a_pass_that_reached_the_venue(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out = tmp_path / "E8_EXEC.json"
    monkeypatch.setattr(ex, "OUT", out)
    monkeypatch.setattr(ex, "ARMED_MARKER", tmp_path / "absent")

    class Up:
        def connect(self) -> Up:
            return self

    monkeypatch.setattr(tl, "TradeLockerVenue", Up)
    monkeypatch.setattr(ex, "run", lambda venue, **k: {
        "status": "OK", "guard": {"equity": 1.0, "room_to_daily_floor": 1.0},
        "sleeves": [], "n_considered": 0, "risk_usd_per_trade": 0.0})
    assert ex.main(["--enable-certified-entries"]) == 0
    assert "venue_ok_at" in json.loads(out.read_text(encoding="utf-8"))
