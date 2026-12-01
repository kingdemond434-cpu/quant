# guard_refresh_34d.ps1 -- one-shot refresh of the pinned adopt guard tree to 34d751ad43, once and
# only once the forge's LIVE branch contains it. Runs as SYSTEM every 5 minutes (task
# QuantGuard-GuardRefresh), from an Admins/SYSTEM-only folder. Steps are One pipe's 12-01 18:37Z
# install_guard C4 checkout step, unchanged; the whole installer is never re-run.
# Until LIVE contains 34d it only logs WAIT. After a successful refresh it writes DONE and every
# later run is a no-op. On any failed post-check it rolls back to 4d61929c7 and writes FAILED (no retry).
# It touches no position, no task, no ACL, and no file outside guard\adopt\tree's git checkout.
$ErrorActionPreference = 'Stop'
$Root = 'C:\ProgramData\QuantBox'
$Dir  = Join-Path $Root 'guard_refresh_data'
$Log  = Join-Path $Dir 'guard_refresh.jsonl'
$Done = Join-Path $Dir 'DONE'
$Fail = Join-Path $Dir 'FAILED'
$T    = Join-Path $Root 'guard\adopt\tree'
$F    = Join-Path $Root 'forge\repos\quant\quant.git'
$LIVE = 'claude/llm-auto-upgrade-verify-gcjac3'
$SHA  = '34d751ad438ae5659ee8a5cad57e04faf98e595d'
$OLD  = '4d61929c7'
$Out  = Join-Path $Root 'state-outbox\guard_refresh'

function Emit([string] $state, [string] $why) {
    $row = [ordered]@{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; state = $state; why = $why; target = $SHA }
    Add-Content -LiteralPath $Log -Value ($row | ConvertTo-Json -Compress) -Encoding UTF8
    try { $null = New-Item -ItemType Directory -Force -Path $Out
          [IO.File]::WriteAllText((Join-Path $Out 'GUARD_REFRESH.json'), ($row | ConvertTo-Json), (New-Object Text.UTF8Encoding($false))) } catch { }
}
function G([string[]] $a) {
    $ErrorActionPreference = 'Continue'
    $o = @(& git -c core.hooksPath=NUL -c safe.directory=* @a 2>&1); $rc = $LASTEXITCODE
    return @{ rc = $rc; out = (($o | ForEach-Object { "$_" }) -join "`n").Trim() }
}

$null = New-Item -ItemType Directory -Force -Path $Dir
if (Test-Path -LiteralPath $Done) { exit 0 }
if (Test-Path -LiteralPath $Fail) { exit 0 }

$r = G @('-C', $F, 'merge-base', '--is-ancestor', $SHA, $LIVE)
if ($r.rc -ne 0) { Emit 'WAIT' "forge LIVE does not contain $($SHA.Substring(0,10)) yet (rc $($r.rc))"; exit 0 }

$prev = (G @('-C', $T, 'rev-parse', 'HEAD')).out
$steps = @(@('-C', $T, 'fetch', '-q', $F, $SHA), @('-C', $T, 'checkout', '-q', '--detach', $SHA))
foreach ($s in $steps) {
    $r = G $s
    if ($r.rc -ne 0) { Emit 'FAILED' "git $($s[2]) rc $($r.rc): $($r.out)"; $null = G @('-C', $T, 'checkout', '-q', '--detach', $OLD); New-Item -ItemType File -Force -Path $Fail | Out-Null; exit 1 }
}
$bad = @()
if ((G @('-C', $T, 'rev-parse', 'HEAD')).out -ne $SHA) { $bad += 'HEAD is not the target' }
if ((G @('-C', $T, 'status', '--porcelain')).out) { $bad += 'tree not clean' }
if ((G @('-C', $F, 'merge-base', '--is-ancestor', $SHA, $LIVE)).rc -ne 0) { $bad += 'target not in LIVE (lock 2)' }
$okSids = @('S-1-5-32-544', 'S-1-5-18')
foreach ($ace in (Get-Acl -LiteralPath (Join-Path $Root 'guard\adopt')).Access) {
    if ("$($ace.AccessControlType)" -ne 'Allow') { continue }
    $sid = $ace.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
    if ($okSids -notcontains $sid) { $bad += "guard\adopt grants $sid" }
}
$qr = (New-Object Security.Principal.NTAccount('quantrun')).Translate([Security.Principal.SecurityIdentifier]).Value
foreach ($p in @((Join-Path $T '.git\config'), (Join-Path $T '.git\hooks'))) {
    $deny = @((Get-Acl -LiteralPath $p).Access | Where-Object { "$($_.AccessControlType)" -eq 'Deny' -and $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $qr })
    if ($deny.Count -eq 0) { $bad += "$p no longer denies quantrun" }
}
if ($bad.Count) {
    $null = G @('-C', $T, 'checkout', '-q', '--detach', $OLD)
    New-Item -ItemType File -Force -Path $Fail | Out-Null
    Emit 'FAILED' ("post-check: " + ($bad -join '; ') + "; rolled back to $OLD")
    exit 1
}
New-Item -ItemType File -Force -Path $Done | Out-Null
Emit 'DONE' "guard tree $prev -> $SHA; all five post-checks pass"
exit 0
