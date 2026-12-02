# diag_pin_writer.ps1 - find why QuantForge-Pin exits 1 every pass since LIVE moved (04:50Z on 12-02).
# READ-ONLY DIAGNOSTIC. Loads the PINNED pin_writer.py (sha checked) and runs its one_pass once with every
# writer replaced by a print: save_pin, restore, archive, refresh, log and run_suites write NOTHING.
# pin.json, the trust folder, rules_changes.jsonl and the forge are left untouched. Prints the traceback,
# per-PR verdict timings and what the pass WOULD have saved (live, t_hash, authorized keys only).
# Never prints a token: forge_get is called as-is and only paths, counts and exception text are printed.
$ErrorActionPreference = 'Stop'
$Py  = 'C:\Program Files\Python314\python.exe'
$Cfg = 'C:\ProgramData\QuantBox\forge\loop.json'
if (-not (Test-Path -LiteralPath $Py)) { Write-Output "DIAG STOP: python missing"; exit 1 }
if (-not (Test-Path -LiteralPath $Cfg)) { Write-Output "DIAG STOP: config missing"; exit 1 }
$Code = @'
import hashlib, importlib.util, json, sys, time, traceback
from pathlib import Path
sys.stderr = sys.stdout
T = Path(r"C:\ProgramData\QuantBox\trust")
PINS = {"pin_writer.py": "9ab6dbdb8b481cd9bf669551f002c36fe8c177b3461babc8cb667a76bff46778",
        "trust_check.py": "ea8a7625e388a80b759ac988b3759857a1981c7ccb079957344f49d59f5e3870"}
for n, h in PINS.items():
    got = hashlib.sha256((T / n).read_bytes()).hexdigest()
    if got != h:
        print("DIAG STOP sha mismatch", n, got); sys.exit(3)
spec = importlib.util.spec_from_file_location("pin_writer_diag", T / "pin_writer.py")
pw = importlib.util.module_from_spec(spec); spec.loader.exec_module(pw)
t0 = time.time()
def el(): return f"{time.time() - t0:7.1f}s"
def save_pin(p, pin):
    print(el(), "DIAG would save_pin live=", pin.get("live"), "t_hash=", pin.get("t_hash"),
          "authorized=", {k: {"head": v.get("head"), "pr": v.get("pr")} for k, v in (pin.get("authorized") or {}).items()},
          "contract_tried=", list((pin.get("contract_tried") or {}).keys()))
pw.save_pin = save_pin
pw.restore = lambda *a, **k: (print(el(), "DIAG restore skipped (no write)") or [])
pw.archive = lambda *a, **k: print(el(), "DIAG archive skipped", str(a[1:])[:80])
pw.refresh = lambda *a, **k: print(el(), "DIAG refresh skipped")
pw.log = lambda rlog, row: print(el(), "DIAG log row", json.dumps(row, default=str)[:400])
def suites(*a, **k):
    print(el(), "DIAG run_suites skipped"); return (False, "diag skipped")
pw.run_suites = suites
orig_lc = pw._load_checker
def lc(folder):
    tc = orig_lc(folder)
    ov, oc = tc.verdict, tc.classify_full
    def verdict(git, base, head, *a, **k):
        s = time.time()
        try:
            r = ov(git, base, head, *a, **k)
        except BaseException as e:
            print(el(), f"DIAG verdict RAISED base={str(base)[:12]} head={str(head)[:12]} after {time.time()-s:.1f}s: {type(e).__name__}: {str(e)[:600]}")
            raise
        print(el(), f"DIAG verdict base={str(base)[:12]} head={str(head)[:12]} ok={r[0]} cls={r[1]} ht={str(r[3])[:12]} {time.time()-s:.1f}s why={str(r[2])[:160]}")
        return r
    def classify_full(*a, **k):
        s = time.time()
        try:
            return oc(*a, **k)
        except BaseException as e:
            print(el(), f"DIAG classify_full RAISED after {time.time()-s:.1f}s: {type(e).__name__}: {str(e)[:600]}")
            raise
    tc.verdict, tc.classify_full = verdict, classify_full
    return tc
pw._load_checker = lc
cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
def forge(path):
    s = time.time()
    try:
        r = pw.forge_get(cfg, path)
    except BaseException as e:
        print(el(), f"DIAG forge_get RAISED {path} after {time.time()-s:.1f}s: {type(e).__name__}: {str(e)[:300]}")
        raise
    if isinstance(r, list) and "/pulls" in path:
        print(el(), f"DIAG forge {path} -> {len(r)} PRs:",
              [(p.get("number"), (p.get("base") or {}).get("ref"), str((p.get("head") or {}).get("sha"))[:12]) for p in r])
    else:
        print(el(), f"DIAG forge {path} -> {type(r).__name__} len={len(r) if hasattr(r, '__len__') else '-'} {time.time()-s:.1f}s")
    return r
try:
    out = pw.one_pass(cfg, forge=forge, suites=suites)
    print(el(), "DIAG one_pass RETURNED", out)
    sys.exit(0)
except SystemExit:
    raise
except BaseException:
    print(el(), "DIAG one_pass RAISED; traceback:")
    traceback.print_exc(file=sys.stdout)
    sys.exit(2)
'@
$F = Join-Path $env:TEMP ("diag_pin_writer_" + [guid]::NewGuid().ToString('N') + '.py')
[IO.File]::WriteAllText($F, $Code, (New-Object Text.UTF8Encoding($false)))
try {
    & $Py -I $F $Cfg
    $rc = $LASTEXITCODE
} finally {
    Remove-Item -LiteralPath $F -Force -ErrorAction SilentlyContinue
}
Write-Output "DIAG_PIN_WRITER DONE rc=$rc"
exit 0
