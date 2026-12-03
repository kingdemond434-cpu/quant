"""The gateway sends NOTHING unless its terminal is the declared Fusion live account (6h pass,
2026-12-03): the box's terminal was found on the FTMO challenge with 168 LIVE Fusion rows behind
nothing but GATEWAY_PAUSED. The binding is in `order_door.send`, the one function every MT5
order_send passes through, and it fails closed."""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

DESK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DESK))

from mt5desk import decision_core as dc  # noqa: E402
from mt5desk import order_door as door  # noqa: E402

LOGIN = 7_000_123


class Terminal:
    def __init__(self, login: Any = LOGIN, server: Any = dc.FUSION_LIVE_SERVER,
                 readable: bool = True) -> None:
        self.login, self.server, self.readable = login, server, readable
        self.sent: list[dict] = []
        self.TRADE_ACTION_DEAL, self.TRADE_ACTION_SLTP = 1, 6

    def account_info(self) -> Any:
        if not self.readable:
            return None
        return SimpleNamespace(login=self.login, server=self.server, trade_mode=2)

    def order_check(self, req: dict) -> Any:
        return SimpleNamespace(retcode=0, comment="ok")

    def order_send(self, req: dict) -> Any:
        self.sent.append(dict(req))
        return SimpleNamespace(retcode=10009, comment="done", order=1, deal=1,
                               volume=req.get("volume"), price=2000.0)

    def last_error(self) -> Any:
        return (0, "")

    def positions_get(self, **_: Any) -> tuple:
        return ()

    def orders_get(self, **_: Any) -> tuple:
        return ()

    def history_deals_get(self, *_: Any, **__: Any) -> tuple:
        return ()


def _open() -> dict:
    return {"action": 1, "symbol": "XAUUSD", "volume": 0.01, "type": 0, "price": 2000.0,
            "sl": 1990.0, "tp": 2020.0, "magic": 7, "comment": "t"}


def _close() -> dict:
    return {"action": 1, "symbol": "XAUUSD", "volume": 0.01, "type": 1, "price": 2000.0,
            "position": 55, "magic": 7, "comment": "close"}


@pytest.fixture(autouse=True)
def _box(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setenv("MT5_ORDER_DOOR_DIR", str(data))
    decl = data / "FUSION_LIVE_ACCOUNT.json"
    decl.write_text(json.dumps({"login": LOGIN, "server": dc.FUSION_LIVE_SERVER}), "utf-8")
    monkeypatch.setattr(dc, "FUSION_ACCOUNT_FILE", decl)
    monkeypatch.setattr(door, "_BINDING_STATE", {})
    return tmp_path


def _binding(tmp: Path) -> dict:
    return json.loads((tmp / "reports" / door.ACCOUNT_BINDING_NAME).read_text("utf-8"))


def test_the_declared_fusion_account_sends(_box: Path) -> None:
    t = Terminal()
    res = door.guard(t, caller="gateway").order_send(_open())
    assert res.retcode == 10009 and len(t.sent) == 1
    assert _binding(_box)["status"] == "OK"


@pytest.mark.parametrize("terminal,status", [
    (Terminal(server="FTMO-Demo"), "ACCOUNT_MISMATCH"),
    (Terminal(login=LOGIN + 1), "ACCOUNT_MISMATCH"),
    (Terminal(readable=False), "ACCOUNT_UNREADABLE"),
])
def test_any_other_terminal_sends_nothing(_box: Path, terminal: Terminal, status: str) -> None:
    g = door.guard(terminal, caller="gateway")
    for req in (_open(), _close()):
        res = g.order_send(req)
        assert res.door_refused and res.door_reason == "account_mismatch"
        assert door.is_door_own_refusal(res)
    assert terminal.sent == []
    pub = _binding(_box)
    assert pub["status"] == status and pub["sends"] == "REFUSED"
    assert str(LOGIN) not in json.dumps(pub)


def test_an_undeclared_account_sends_nothing(_box: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dc, "FUSION_ACCOUNT_FILE", _box / "data" / "absent.json")
    t = Terminal()
    res = door.guard(t, caller="gateway").order_send(_open())
    assert res.door_refused and t.sent == []
    assert _binding(_box)["status"] == "ACCOUNT_UNDECLARED"


def test_an_unreadable_declaration_module_sends_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "mt5desk.decision_core", None)
    t = Terminal()
    res = door.guard(t, caller="gateway").order_send(_open())
    assert res.door_refused and t.sent == []


def test_an_unbound_caller_is_untouched() -> None:
    t = Terminal(server="FTMO-Demo")
    door.guard(t, caller="probe_terminal").order_send(_open())
    assert len(t.sent) == 1


@pytest.mark.parametrize("caller", ["ftmo_executor", "ftmo_follower"])
def test_the_ftmo_lanes_re_read_their_binding_at_every_send(monkeypatch: pytest.MonkeyPatch,
                                                            caller: str) -> None:
    from prop import ftmo_follower as fw
    answers = iter([("sha256:" + "a" * 16, {}, "account bound"),
                    (None, {}, "the terminal is on another account than "
                               "data/FTMO_LIVE_ACCOUNT.json declares; nothing is done")])
    monkeypatch.setattr(fw, "bound_account", lambda mt5: next(answers))
    t = Terminal(server="FTMO-Server2")
    g = door.guard(t, caller=caller)
    assert g.order_send(_open()).retcode == 10009              # bound: sent
    res = g.order_send(_close())                               # switched under the lane: refused
    assert res.door_refused and res.door_reason == "account_mismatch"
    assert len(t.sent) == 1
    assert door._BINDING_STATE[caller]["status"] == "ACCOUNT_MISMATCH"


def test_an_unkeyable_ftmo_identity_is_unreadable_and_its_text_unpublished(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from prop import ftmo_follower as fw
    monkeypatch.setattr(fw, "bound_account",
                        lambda mt5: (None, {}, "gold OCO identity: login 123 on FTMO-Server2"))
    status, why = door.account_binding(Terminal(), "ftmo_executor")
    assert status == "ACCOUNT_UNREADABLE" and "123" not in why and "Server2" not in why


def test_an_undeclared_ftmo_account_sends_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    from prop import ftmo_follower as fw
    monkeypatch.setattr(fw, "ACCOUNT_FILE", Path("/nonexistent/FTMO_LIVE_ACCOUNT.json"))
    t = Terminal(server="FTMO-Server2")
    res = door.guard(t, caller="ftmo_executor").order_send(_open())
    assert res.door_refused and t.sent == []
    assert door._BINDING_STATE["ftmo_executor"]["status"] == "ACCOUNT_UNDECLARED"


def test_the_ftmo_lanes_bind_through_the_door_with_their_own_caller_names() -> None:
    assert door.CALLER_ACCOUNT["ftmo_executor"] == door.CALLER_ACCOUNT["ftmo_follower"] == "ftmo"
    for rel, name in (("prop/ftmo_executor.py", "ftmo_executor"),
                      ("prop/ftmo_follower.py", "ftmo_follower")):
        assert f'_door.guard(mt5, caller="{name}"' in (DESK / rel).read_text("utf-8")


def test_retried_refusals_are_one_ledger_row_and_a_count(_box: Path) -> None:
    g = door.guard(Terminal(server="FTMO-Demo"), caller="gateway")
    for _ in range(5):
        g.order_send(_close())
    rows = [json.loads(x) for x in door.ledger_path().read_text("utf-8").splitlines()]
    assert sum(1 for r in rows if r.get("reason") == "account_mismatch") == 1
    assert door._BINDING_STATE["gateway"]["count"] == 5       # every retry is counted
    assert _binding(_box)["attempts_since"] == 1              # report: on change or after 60s


def test_ok_sends_rewrite_the_report_on_change_or_once_a_minute(_box: Path,
                                                                monkeypatch: pytest.MonkeyPatch
                                                                ) -> None:
    writes: list[str] = []
    real = door.publish_binding

    def spy(caller: str, status: str, *a: Any, **k: Any) -> None:
        writes.append(status)
        real(caller, status, *a, **k)

    monkeypatch.setattr(door, "publish_binding", spy)
    g = door.guard(Terminal(), caller="gateway")
    for _ in range(4):
        g.order_send(_open())
    assert writes == ["OK"]
    door.guard(Terminal(server="FTMO-Demo"), caller="gateway").order_send(_open())
    assert writes == ["OK", "ACCOUNT_MISMATCH"]


# ------------------------------------------------------------------ the fence
def test_the_gateway_is_bound_to_fusion_and_binds_through_the_door() -> None:
    assert door.CALLER_ACCOUNT["gateway"] == "fusion"
    src = (DESK / "mt5desk" / "gateway.py").read_text("utf-8")
    assert '_door.guard(mt5, caller="gateway"' in src


def test_send_checks_the_binding_before_any_venue_call() -> None:
    tree = ast.parse((DESK / "mt5desk" / "order_door.py").read_text("utf-8"))
    send = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "send")
    calls = [(c.lineno, ast.unparse(c.func)) for c in ast.walk(send) if isinstance(c, ast.Call)]
    first_binding = min(ln for ln, f in calls if f == "account_binding")
    venue = [ln for ln, f in calls if f.startswith("mt5.") or f in ("_check", "venue_evidence")]
    assert venue and first_binding < min(venue)


def test_no_mt5desk_module_sends_on_the_raw_module() -> None:
    bad = []
    for p in sorted((DESK / "mt5desk").glob("*.py")):
        if p.name == "order_door.py":
            continue
        for i, line in enumerate(p.read_text("utf-8").splitlines(), 1):
            code = line.split("#", 1)[0]
            if "door_raw" in code and "order_send" in code:
                bad.append(f"{p.name}:{i}")
    assert not bad, f"order_send on the unguarded module: {bad}"
