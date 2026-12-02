"""Launcher for the FTMO inactivity organ (Audit 2026-12-02 07:19Z: outside the sealed tree until a release carries it)."""
import importlib.util, sys
from pathlib import Path
DESK = Path(r"C:\opt\quant\desks\mt5")
for p in (str(DESK), str(DESK / "research"), str(DESK.parent.parent)):
    if p not in sys.path:
        sys.path.insert(0, p)
spec = importlib.util.spec_from_file_location("ftmo_inactivity", Path(__file__).with_name("ftmo_inactivity.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
mod.OUT = DESK / "reports" / "FTMO_INACTIVITY.json"  # the desk's report, where the scoreboard reads it
mod.LOG = DESK / "logs" / "ftmo_inactivity.log"
raise SystemExit(mod.main())
