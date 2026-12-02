# close_superseded_prs.ps1 - close the 7 superseded TRUST PRs that sit ahead of #158 in the pin writer's
# newest-first PR list, so one pin pass reaches #158 inside the task's 3 h limit (Audit ruling
# 2026-12-02 07:29Z item 5: closing a PR is not C9). Each closed branch comes back as a merge-up onto
# LIVE after #158 merges, re-CLEARed at its new head. REVERSIBLE: a closed PR reopens.
# For each PR: GET it, require state open, base = LIVE and head sha = the pinned prefix, else SKIP it;
# then one comment and PATCH state=closed. Acts as the forge user `claude` (box-tokens\claude.token:
# a thread's authority - claude/* branches and comments). The token is read inside python and never
# printed; only PR numbers, HTTP status codes and shas are printed. Touches nothing else.
$ErrorActionPreference = 'Continue'
$Cfg = 'C:\ProgramData\QuantBox\forge\loop.json'
$Py  = 'C:\Program Files\Python314\python.exe'
$Code = @'
import json, ssl, sys, urllib.request, urllib.error
from pathlib import Path
cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
token = (Path(cfg["tokens"]) / "claude.token").read_text(encoding="ascii").strip()
ctx = ssl.create_default_context(cafile=str(cfg["ca"])); ctx.check_hostname = False
LIVE = "claude/llm-auto-upgrade-verify-gcjac3"
PRS = {172: "7bfffbb8bc87", 171: "acf61a27803f", 170: "05c7d8693ac4", 169: "9bf3ed4c926a",
       168: "5ba33e740e30", 167: "4fbaec6e40c2", 164: "ceb0852b3094"}
NOTE = ("Closed as superseded (Audit ruling 2026-12-02 07:29Z, item 5): this TRUST head sits ahead of "
        "#158 in the pin writer's newest-first list and its pass cannot reach #158 inside 3 h. "
        "The branch returns as a merge-up onto LIVE after #158 merges, re-CLEARed at its new head.")
def call(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(f"{str(cfg['forge_url']).rstrip('/')}/api/v1{path}", data=data, method=method,
                                 headers={"Authorization": f"token {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, None
done = 0
for n, want in PRS.items():
    s, p = call("GET", f"/repos/quant/quant/pulls/{n}")
    if s != 200 or not p:
        print(f"PR #{n} SKIP: GET {s}"); continue
    head = str((p.get("head") or {}).get("sha") or ""); base = (p.get("base") or {}).get("ref")
    if p.get("state") != "open" or base != LIVE or not head.startswith(want):
        print(f"PR #{n} SKIP: state={p.get('state')} base_is_live={base == LIVE} head={head[:12]} want={want}"); continue
    s1, _ = call("POST", f"/repos/quant/quant/issues/{n}/comments", {"body": NOTE})
    s2, q = call("PATCH", f"/repos/quant/quant/pulls/{n}", {"state": "closed"})
    print(f"PR #{n} head={head[:12]} comment={s1} close={s2} state_now={(q or {}).get('state')}")
    done += (s2 in (200, 201) and (q or {}).get("state") == "closed")
print(f"CLOSED {done} of {len(PRS)}")
'@
$F = Join-Path $env:TEMP ("close_prs_" + [guid]::NewGuid().ToString('N') + '.py')
[IO.File]::WriteAllText($F, $Code, (New-Object Text.UTF8Encoding($false)))
try { & $Py -I $F $Cfg; $rc = $LASTEXITCODE } finally { Remove-Item -LiteralPath $F -Force -ErrorAction SilentlyContinue }
Write-Output "CLOSE_SUPERSEDED DONE rc=$rc"
exit 0
