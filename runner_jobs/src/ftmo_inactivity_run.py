"""Launcher for the FTMO inactivity organ, outside the sealed tree until a release carries it.

Run ONLY as `python -I run.py` (Audit 2026-12-02 07:21Z MF1): elevated, so no world-creatable directory
(C:\\ProgramData, C:\\, %TEMP%) may ever sit on sys.path. The desk's prop.ftmo_follower is imported
FIRST and its location asserted, so the module's own `from prop import ftmo_follower` hits the cache;
the paths the module prepends for itself are then stripped before main() imports anything else.
"""
import importlib.util
import sys
from pathlib import Path

DESK = Path(r"C:\opt\quant\desks\mt5")
TRUSTED = [str(DESK), str(DESK / "research"), str(DESK.parent.parent)]
for p in reversed(TRUSTED):
    if p not in sys.path:
        sys.path.insert(0, p)

import prop.ftmo_follower as _fw  # noqa: E402

if not Path(_fw.__file__).resolve().is_relative_to(DESK / "prop"):
    sys.exit(f"ftmo_follower resolved outside the desk: {_fw.__file__}")

spec = importlib.util.spec_from_file_location("ftmo_inactivity", Path(__file__).with_name("ftmo_inactivity.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
if mod._fw is not _fw:
    sys.exit("ftmo_inactivity bound a different ftmo_follower")
# drop exactly the entries the module prepended for itself (organs, organs\research, C:\ProgramData)
_m = Path(mod.__file__).resolve().parents[1]
_own = {str(_m), str(_m / "research"), str(_m.parent.parent)}
sys.path[:] = [p for p in sys.path if p not in _own]
_bad = [p for p in sys.path if not p or p.lower().rstrip("\\") in ("c:", "c:\\programdata")
        or p.lower().startswith(("c:\\programdata\\", "c:\\windows\\temp"))]
if _bad:
    sys.exit(f"world-creatable or empty entries on sys.path: {_bad}")
mod.OUT = DESK / "reports" / "FTMO_INACTIVITY.json"  # the desk's report, where the scoreboard reads it
mod.LOG = DESK / "logs" / "ftmo_inactivity.log"
raise SystemExit(mod.main())
