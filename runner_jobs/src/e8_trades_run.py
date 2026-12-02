"""Launcher for the E8 trades organ, outside the sealed tree until a release carries it.

Run ONLY as `python -I run.py` (Audit MF1 rule for elevated organs, 2026-12-02): no world-creatable
directory (C:\\ProgramData, C:\\, %TEMP%) may sit on sys.path. Every desk module e8_trades imports
lazily is imported HERE first and its location asserted under the live desk, so the module's own
`from prop import ...` / `from mt5desk import ...` hit the cache; the paths the module prepends for
itself are then stripped before main() runs. OUT / PUBLIC_OUT are pointed at the desk's reports.
"""
import importlib
import importlib.util
import sys
from pathlib import Path

DESK = Path(r"C:\opt\quant\desks\mt5")
TRUSTED = [str(DESK), str(DESK / "research"), str(DESK.parent.parent)]
for p in reversed(TRUSTED):
    if p not in sys.path:
        sys.path.insert(0, p)

NEEDED = {"prop.e8_executor": "usd_loss_per_lot", "prop.e8_guard": "load_state",
          "prop.tradelocker_venue": "load_credentials", "mt5desk.cross_account": "expected_key"}
for name, attr in NEEDED.items():
    m = importlib.import_module(name)
    if not Path(m.__file__).resolve().is_relative_to(DESK):
        sys.exit(f"{name} resolved outside the desk: {m.__file__}")
    if not hasattr(m, attr):
        sys.exit(f"{name} on this box has no {attr}: the box tree predates e8_trades")

spec = importlib.util.spec_from_file_location("e8_trades", Path(__file__).with_name("e8_trades.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
_m = Path(mod.__file__).resolve().parents[1]
_own = {str(_m), str(_m / "research"), str(_m.parent.parent)}
sys.path[:] = [p for p in sys.path if p not in _own]
_bad = [p for p in sys.path if not p or p.lower().rstrip("\\") in ("c:", "c:\\programdata")
        or p.lower().startswith(("c:\\programdata\\", "c:\\windows\\temp"))]
if _bad:
    sys.exit(f"world-creatable or empty entries on sys.path: {_bad}")
mod.OUT = DESK / "reports" / "E8_TRADES.json"                # LOCAL only, never published
mod.PUBLIC_OUT = DESK / "reports" / "E8_TRADES_PUBLIC.json"  # the only one in $reportPaths
raise SystemExit(mod.main())
