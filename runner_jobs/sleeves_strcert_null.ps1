# sleeves_strcert_null.ps1 - DATA-ONLY stopgap for the frozen allocator book (Audit ruling 2026-12-02 17:41Z, route (d)).
# Every pf_allocator pass since 11-21 dies in _rostered_certificates on a STANDBY row whose "certificate" is a bare string
# (the generic promoter's key form). Code fix 92b8edbbc is CLEAR and rides release 34d751ad43; until it lands, this sets
# that row's "certificate" to null (the shape 9 STANDBY rows already carry, skipped by the allocator and handled by the
# promoter: _certificate_key / cost_basis_of fall back to the name) and keeps the original under "certificate_key".
# desks/mt5/data/sleeves.json is NON_CODE state (libs/ops/release.py NON_CODE), not governed state, not sealed.
# Discipline: STOP if any promoter.py process is running; backup copy kept beside the file; atomic replace; re-read.
# Touches ONLY STANDBY rows whose certificate is neither a dict nor null. No other field, row or file changes.
$ErrorActionPreference = 'Stop'
$Py = 'C:\Program Files\Python314\python.exe'
$Code = @'
import json, os, shutil, sys
from datetime import UTC, datetime
import psutil
P = r"C:\opt\quant\desks\mt5\data\sleeves.json"
for p in psutil.process_iter(["cmdline"]):
    try:
        c = " ".join(p.info["cmdline"] or [])
    except Exception:
        continue
    if "promoter.py" in c:
        print(f"SLEEVES_STRCERT STOP: promoter running pid {p.pid}")
        sys.exit(3)
raw = open(P, "rb").read()
doc = json.loads(raw.decode("utf-8"))
rows = doc.get("sleeves")
if not isinstance(rows, list):
    print("SLEEVES_STRCERT STOP: no sleeves list")
    sys.exit(4)
stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
changed = []
for r in rows:
    if not isinstance(r, dict) or str(r.get("status") or "").upper() != "STANDBY":
        continue
    c = r.get("certificate")
    if c is None or isinstance(c, dict):
        continue
    r["certificate_key"] = c
    r["certificate"] = None
    r["certificate_note"] = (f"{stamp}: bare-string certificate moved to certificate_key; it crashed every "
                             "pf_allocator pass since 11-21 (Audit route d, until 92b8edbbc lands)")
    changed.append(str(r.get("name")))
print(f"rows={len(rows)} standby_bare_string={len(changed)}")
if not changed:
    print("SLEEVES_STRCERT NOTHING_TO_DO")
    sys.exit(0)
bak = P + f".bak-strcert-{stamp}"
shutil.copy2(P, bak)
tmp = P + f".tmp-strcert-{os.getpid()}"
with open(tmp, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(doc, indent=2))
os.replace(tmp, P)
back = json.loads(open(P, encoding="utf-8").read())["sleeves"]
left = [r.get("name") for r in back if isinstance(r, dict) and str(r.get("status") or "").upper() == "STANDBY"
        and r.get("certificate") is not None and not isinstance(r.get("certificate"), dict)]
print(f"backup {bak} bytes={os.path.getsize(bak)}")
print(f"after rows={len(back)} standby_bare_string_left={len(left)}")
for n in changed:
    print(f"CHANGED {n}")
print("SLEEVES_STRCERT DONE" if not left and len(back) == len(rows) else "SLEEVES_STRCERT STOP: readback mismatch")
sys.exit(0 if not left and len(back) == len(rows) else 5)
'@
if (-not (Test-Path -LiteralPath $Py)) { Write-Output "SLEEVES_STRCERT STOP: no python"; exit 1 }
$Code | & $Py -I -
$rc = $LASTEXITCODE
Write-Output "python exit $rc"
exit $rc
