"""Quant-BoxRecover (ops/box/box_recover.ps1) and its off-box rescuer (ops/box_rescue_worker).

The decision function is pure, so its scenarios run anywhere pwsh exists (tests/ops/
box_recover_scenarios.ps1); the static checks run everywhere.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "ops" / "box" / "box_recover.ps1"
CONFIG = ROOT / "ops" / "box" / "box_recover.json"
WORKER = ROOT / "ops" / "box_rescue_worker"


def test_no_cim_in_the_recover_script() -> None:
    # CIM has hung on the trading box; the last-resort layer must not depend on it.
    code = SCRIPT.read_text(encoding="utf-8")
    banned = r"Get-CimInstance|Get-WmiObject|Get-ScheduledTask\b|Register-ScheduledTask"
    assert not re.search(banned, code)


def test_config_is_valid_and_bounded() -> None:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    assert cfg["max_reboots_7d"] <= 3 and cfg["min_reboot_gap_h"] >= 6
    assert cfg["boot_grace_min"] >= 30
    assert any(b["critical"] for b in cfg["beats"])


def test_no_box_address_or_secret_in_the_worker() -> None:
    # the repository is public: the box's address is learned from its beat, secrets live in
    # Cloudflare's store
    for p in WORKER.rglob("*"):
        if p.is_file() and "test" not in p.parts:
            text = p.read_text(encoding="utf-8")
            assert not re.search(r"\b\d{1,3}(\.\d{1,3}){3}\b", text), p
            assert "CONTABO_API_PASSWORD =" not in text, p


@pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh not installed")
def test_decision_scenarios() -> None:
    scenarios = str(ROOT / "tests/ops/box_recover_scenarios.ps1")
    out = subprocess.run(["pwsh", "-NoProfile", "-File", scenarios],
                         capture_output=True, text=True, timeout=120, check=True).stdout
    expect = {
        "healthy": "OK reboot=False", "mem pass 1": "DEGRADED False",
        "mem pass 2": "REBOOTING True",
        "after reboot 1h": "REBOOT_DEFERRED_BUDGET", "grace": "REBOOT_WANTED_BOOT_GRACE",
        "kick": "MT5-StallWatch DEGRADED", "kick 5m later": "0 wedged=2", "closed": "OK kicks=0",
        "noautologon": "DEGRADED False", "nodesktop": "REBOOTING DESKTOP",
        "hold": "REBOOT_WANTED_HOLD",
    }
    lines = {ln.split(":")[0].strip(): ln.split(":", 1)[1].strip()
             for ln in out.splitlines() if ":" in ln}
    for k, v in expect.items():
        assert lines.get(k, "").startswith(v), (k, lines.get(k))


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_worker_unit_tests() -> None:
    r = subprocess.run(["node", "--test", "test/rescue.test.mjs"], cwd=WORKER,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout[-2000:]
