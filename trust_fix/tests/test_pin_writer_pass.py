"""pin_writer.one_pass (ops/box_git/pin_writer.py): one PR's error never costs the pass.

Measured 2026-12-02: a 403 reading PR #171's comments (token without issue scope) raised out of
the PR loop on every pass, before save_pin, so LIVE was never recorded and no other PR's owner
AUTHORIZE could be. These tests pin the repair: per-PR ALERT and continue, a save after every PR,
a verdict cache keyed (LIVE, head, pinned T), and a pass budget under the task's 3 h limit."""
from __future__ import annotations

import json
import sys
import types
import urllib.error
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ops.box_git import pin_writer as PW  # noqa: E402

LIVE_SHA = "1" * 40
H171, H158 = "a" * 40, "b" * 40


def _fake_checker(calls: list[str]) -> Any:
    tc = types.SimpleNamespace()

    def strict_git(*_pre: str) -> Any:
        def g(*a: str) -> str:
            assert a[0] == "rev-parse"
            return LIVE_SHA + "\n"
        return g

    def verdict(_git: Any, base: str, head: str, _pin: Any, _policy: Any) -> tuple:
        calls.append(head)
        return (False, "TRUST", "frozen", {H171: "T171", H158: "T158"}[head])

    tc.strict_git, tc.verdict = strict_git, verdict
    tc.load_policy = lambda text: json.loads(text)
    tc.classify_full = lambda *a, **k: ("TRUST", "", [], [])
    return tc


def _setup(tmp: Path, monkeypatch: Any, calls: list[str]) -> tuple[Path, dict[str, Any]]:
    (tmp / "TRUST_SET.json").write_text("{}", encoding="utf-8")
    (tmp / "pin.json").write_text(json.dumps({"t_hash": "T0", "live": "0" * 40, "history": [],
                                              "files": {}}), encoding="utf-8")
    monkeypatch.setattr(PW, "_load_checker", lambda folder: _fake_checker(calls))
    cfg = {"bare": str(tmp), "rules_log": str(tmp / "rules.jsonl")}
    return tmp, cfg


def _forge(path: str) -> Any:
    if "/pulls" in path:
        return [{"number": n, "base": {"ref": PW.LIVE}, "head": {"sha": h}}
                for n, h in ((171, H171), (158, H158))]
    if "/issues/171/" in path:
        raise urllib.error.HTTPError(path, 403, "Forbidden", None, None)  # type: ignore[arg-type]
    return [{"id": 354, "body": f"AUTHORIZE TRUST {H158}", "user": {"login": PW.OWNER_LOGIN},
             "created_at": "t", "updated_at": "t"}]


def _rows(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(cfg["rules_log"]).read_text().splitlines()]


def test_a_403_on_one_pr_still_saves_the_pin_and_records_another_authorize(
        tmp_path: Path, monkeypatch: Any) -> None:
    calls: list[str] = []
    folder, cfg = _setup(tmp_path, monkeypatch, calls)
    # LIVE moved: the old verdict path must not run here, so pin live == LIVE_SHA
    pin = json.loads((folder / "pin.json").read_text())
    pin["live"] = LIVE_SHA
    (folder / "pin.json").write_text(json.dumps(pin))
    out = PW.one_pass(cfg, folder=folder, forge=_forge)
    saved = json.loads((folder / "pin.json").read_text())
    assert saved["live"] == LIVE_SHA
    assert saved["authorized"]["T158"]["pr"] == 158 and saved["authorized"]["T158"]["head"] == H158
    assert "T171" not in saved["authorized"]
    assert any(line.startswith("ALERT PR #171") for line in out)
    alerts = [r for r in _rows(cfg) if r["class"] == "ALERT"]
    assert alerts and alerts[0]["pr"] == 171 and "HTTPError" in alerts[0]["why"]


def test_verdicts_are_cached_per_live_head_and_pinned_t(tmp_path: Path, monkeypatch: Any) -> None:
    calls: list[str] = []
    folder, cfg = _setup(tmp_path, monkeypatch, calls)
    pin = json.loads((folder / "pin.json").read_text())
    pin["live"] = LIVE_SHA
    (folder / "pin.json").write_text(json.dumps(pin))
    PW.one_pass(cfg, folder=folder, forge=_forge)
    assert calls == [H171, H158]
    PW.one_pass(cfg, folder=folder, forge=_forge)
    assert calls == [H171, H158]  # second pass: both from the cache
    pin = json.loads((folder / "pin.json").read_text())
    pin["t_hash"] = "T1"  # a new pinned T invalidates every cached verdict
    (folder / "pin.json").write_text(json.dumps(pin))
    PW.one_pass(cfg, folder=folder, forge=_forge)
    assert calls == [H171, H158, H171, H158]
    keys = json.loads((folder / "pin.json").read_text())["verdict_cache"]
    assert all(k.startswith(f"{LIVE_SHA}:") and k.endswith(":T1") for k in keys)


def test_the_pass_budget_stops_the_loop_but_live_is_saved(tmp_path: Path, monkeypatch: Any) -> None:
    calls: list[str] = []
    folder, cfg = _setup(tmp_path, monkeypatch, calls)
    pin = json.loads((folder / "pin.json").read_text())
    pin["live"] = LIVE_SHA
    (folder / "pin.json").write_text(json.dumps(pin))
    cfg["pin_pass_budget_s"] = -1
    out = PW.one_pass(cfg, folder=folder, forge=_forge)
    saved = json.loads((folder / "pin.json").read_text())
    assert calls == [] and any(line.startswith("BUDGET") for line in out)
    assert saved["live"] == LIVE_SHA  # LIVE is recorded even when no PR was reached
    assert PW.PASS_BUDGET_S < 3 * 3600


def test_an_error_inside_the_live_moved_step_is_not_swallowed(tmp_path: Path, monkeypatch: Any) -> None:
    """Only the PR loop is guarded: a failure deciding whether LIVE may move still stops the pass
    with the pin untouched (fail closed), exactly as before."""
    calls: list[str] = []
    folder, cfg = _setup(tmp_path, monkeypatch, calls)
    before = (folder / "pin.json").read_text()
    tc = _fake_checker(calls)

    def boom(*a: Any, **k: Any) -> tuple:
        raise RuntimeError("cannot measure")
    tc.verdict = boom
    monkeypatch.setattr(PW, "_load_checker", lambda folder: tc)
    try:
        PW.one_pass(cfg, folder=folder, forge=_forge)
    except RuntimeError:
        pass
    else:
        raise AssertionError("the LIVE-moved verdict error must propagate")
    assert (folder / "pin.json").read_text() == before
