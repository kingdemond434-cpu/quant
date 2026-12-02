# adopt_token_issue_read.ps1 - give the pin writer's forge token the read it was designed with.
# Measured 2026-12-02: adopt.token was minted "read:repository" only (install_box_forge.ps1:301), so
# pin_writer's GET /issues/{n}/comments returns 403 (gitea: tokenRequiresScopes) and every pass dies.
# This job mints ONE new token for forge user `adopt` with scopes read:repository,read:issue (no write
# scope, no new authority), proves it reads a PR's comments, then swaps it in. The old token file is
# KEPT renamed (adopt.token.readrepo-<stamp>, same ACL) - nothing deleted. No token value is ever
# printed or logged: only exit codes, HTTP status codes, the token NAME and its scopes.
# Run as SYSTEM by QuantGuard-Runner, exact sha, no edits. Audit conditions 2026-12-02 06:44Z.
$ErrorActionPreference = 'Stop'
$Forge  = 'C:\ProgramData\QuantBox\forge'
$Bin    = Join-Path $Forge 'gitea.exe'
$Ini    = Join-Path $Forge 'custom\conf\app.ini'
$Tokens = Join-Path $Forge 'box-tokens'
$Cfg    = Join-Path $Forge 'loop.json'
$Py     = 'C:\Program Files\Python314\python.exe'
$Scopes = 'read:repository,read:issue'
$Stamp  = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$Name   = "box-pinread-$Stamp"
$Old    = Join-Path $Tokens 'adopt.token'
$New    = Join-Path $Tokens 'adopt.token.new'
$Keep   = Join-Path $Tokens "adopt.token.readrepo-$Stamp"
function Stop-Here([string]$m) { Write-Output "ADOPT_TOKEN STOP: $m"; exit 1 }

$id = [Security.Principal.WindowsIdentity]::GetCurrent()
if (-not (New-Object Security.Principal.WindowsPrincipal($id)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated' }
foreach ($p in @($Bin, $Ini, $Cfg, $Py, $Old)) { if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { Stop-Here "missing: $p" } }
if (Test-Path -LiteralPath $New) { Stop-Here 'adopt.token.new already exists (an earlier run did not finish); stopping for a human look' }

# The read-back: the exact request the pin writer makes, with the token read from a file path given
# as an argument. Prints only status codes.
$Code = @'
import json, ssl, sys, urllib.request, urllib.error
from pathlib import Path
cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
token = Path(sys.argv[2]).read_text(encoding="ascii").strip()
ctx = ssl.create_default_context(cafile=str(cfg["ca"])); ctx.check_hostname = False
def get(path):
    req = urllib.request.Request(f"{str(cfg['forge_url']).rstrip('/')}/api/v1{path}",
                                 headers={"Authorization": f"token {token}"})
    try:
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, None
s1, prs = get("/repos/quant/quant/pulls?state=open&limit=1")
s2, com = get("/repos/quant/quant/issues/158/comments?limit=1")
print(f"READBACK pulls={s1} comments={s2} comments_is_list={isinstance(com, list)}")
sys.exit(0 if (s1 == 200 and s2 == 200 and isinstance(com, list)) else 4)
'@
$F = Join-Path $env:TEMP ("adopt_readback_" + [guid]::NewGuid().ToString('N') + '.py')
[IO.File]::WriteAllText($F, $Code, (New-Object Text.UTF8Encoding($false)))
try {
    # native calls: PS 5.1 turns any stderr line into a terminating error under 'Stop'; judge by exit code
    $ErrorActionPreference = 'Continue'
    # 1. mint (stdout captured into a variable, never written to output)
    $out = & $Bin --config $Ini --work-path $Forge admin user generate-access-token --username adopt --token-name $Name --scopes $Scopes --raw 2>$null
    $rc = $LASTEXITCODE
    $tok = (($out | Out-String).Trim())
    if ($rc -ne 0 -or $tok -notmatch '^[0-9a-f]{40}$') { $tok = $null; Stop-Here "mint failed (exit $rc; not one 40-hex line)" }
    # 2. write beside the old one: inherits the box-tokens ACL, exactly as adopt.token does
    [IO.File]::WriteAllText($New, $tok, (New-Object Text.ASCIIEncoding))
    $tok = $null; $out = $null
    Write-Output "MINTED user=adopt token_name=$Name scopes=$Scopes"
    # 3. prove the new token reads what the pin writer needs BEFORE touching the old one
    & $Py -I $F $Cfg $New
    if ($LASTEXITCODE -ne 0) { Stop-Here "new token read-back failed (exit $LASTEXITCODE); adopt.token untouched, adopt.token.new left for a human look" }
    # 4. swap: old kept renamed, new into place
    $ErrorActionPreference = 'Stop'
    Move-Item -LiteralPath $Old -Destination $Keep
    Move-Item -LiteralPath $New -Destination $Old
    $ErrorActionPreference = 'Continue'
    & $Py -I $F $Cfg $Old
    if ($LASTEXITCODE -ne 0) { Stop-Here "read-back after the swap failed (exit $LASTEXITCODE)" }
    Write-Output "SWAPPED adopt.token now $Name ($Scopes); previous kept as $(Split-Path $Keep -Leaf)"
    # 5. one row in the rules-change log: name and scopes only
    try {
        $rl = (Get-Content -LiteralPath $Cfg -Raw | ConvertFrom-Json).rules_log
        if ($rl) {
            $row = [ordered]@{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; by = 'runner job adopt_token_issue_read'
                               class = 'TOKEN'; user = 'adopt'; token_name = $Name; scopes = $Scopes
                               why = 'pin_writer forge_get 403 on /issues/{n}/comments (adopt minted read:repository only)'
                               undo = "move adopt.token.readrepo-$Stamp back to adopt.token" }
            Add-Content -LiteralPath $rl -Value ($row | ConvertTo-Json -Compress) -Encoding UTF8
            Write-Output "LOGGED rules_log row class=TOKEN"
        }
    } catch { Write-Output "rules_log row not written: $($_.Exception.Message)" }
} finally {
    Remove-Item -LiteralPath $F -Force -ErrorAction SilentlyContinue
}
Write-Output 'ADOPT_TOKEN DONE'
exit 0
