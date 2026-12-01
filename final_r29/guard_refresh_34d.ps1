# guard_refresh_34d.ps1 -- one-shot refresh of the pinned adopt guard tree to 34d751ad43, once and
# only once the forge's LIVE branch contains it. Runs as SYSTEM every 5 minutes (task
# QuantGuard-GuardRefresh), from an Admins/SYSTEM-only folder. The git steps are One pipe's 12-01 18:37Z
# install_guard C4 checkout step, unchanged; the whole installer is never re-run.
# Audit 12-01 18:42Z: MF1 every trust check on the tree runs BEFORE any git call in it; MF2 git.exe is an
# absolute path whose folder only Admins/SYSTEM/TrustedInstaller can write; S1 the tree must be at the full
# r24 sha (or already at 34d -> DONE); S2 a rollback re-reads HEAD; S3 the FAILED latch is written first.
# Until LIVE contains 34d it only logs WAIT. DONE or FAILED makes every later run a no-op (no retry).
# It touches no position, no task, no ACL, and nothing outside guard\adopt\tree's git checkout.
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
$OLD  = '4d61929c7d35a304ccdf6b6e235f3662d7cd82f5'
$Git  = 'C:\Program Files\Git\cmd\git.exe'
$Out  = Join-Path $Root 'state-outbox\guard_refresh'
$OkW  = @('S-1-5-32-544', 'S-1-5-18', 'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464')  # Admins, SYSTEM, TrustedInstaller
$Wr   = [int]([Security.AccessControl.FileSystemRights]::WriteData -bor [Security.AccessControl.FileSystemRights]::AppendData -bor [Security.AccessControl.FileSystemRights]::Delete -bor [Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership)
# no system or global git config is read; hooks and fsmonitor are off on every call
$env:GIT_CONFIG_NOSYSTEM = '1'
$env:GIT_CONFIG_GLOBAL = 'NUL'
$env:GIT_TERMINAL_PROMPT = '0'

function Emit([string] $state, [string] $why, [hashtable] $extra = @{}) {
    $row = [ordered]@{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; state = $state; why = $why; target = $SHA }
    foreach ($k in $extra.Keys) { $row[$k] = $extra[$k] }
    try { Add-Content -LiteralPath $Log -Value ($row | ConvertTo-Json -Compress) -Encoding UTF8 } catch { }
    try { $null = New-Item -ItemType Directory -Force -Path $Out
          [IO.File]::WriteAllText((Join-Path $Out 'GUARD_REFRESH.json'), ($row | ConvertTo-Json), (New-Object Text.UTF8Encoding($false))) } catch { }
}
function Latch-Fail([string] $why, [hashtable] $extra = @{}) {
    New-Item -ItemType File -Force -Path $Fail | Out-Null
    Emit 'FAILED' $why $extra
    exit 1
}
function G([string[]] $a) {
    $ErrorActionPreference = 'Continue'
    $o = @(& $Git -c core.hooksPath=NUL -c core.fsmonitor=false -c safe.directory=* @a 2>&1); $rc = $LASTEXITCODE
    return @{ rc = $rc; out = (($o | ForEach-Object { "$_" }) -join "`n").Trim() }
}
function Sid($ace) { return $ace.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value }

$null = New-Item -ItemType Directory -Force -Path $Dir
if (Test-Path -LiteralPath $Done) { exit 0 }
if (Test-Path -LiteralPath $Fail) { exit 0 }

# ---- MF2: the git binary, before it is ever run ----
if (-not (Test-Path -LiteralPath $Git -PathType Leaf)) { Latch-Fail "pinned git $Git is missing" }
foreach ($p in @((Split-Path -Parent $Git), $Git)) {
    foreach ($ace in (Get-Acl -LiteralPath $p).Access) {
        if ("$($ace.AccessControlType)" -ne 'Allow') { continue }
        if ([int]$ace.PropagationFlags -band [int][Security.AccessControl.PropagationFlags]::InheritOnly) { continue }
        if ((([int]$ace.FileSystemRights) -band $Wr) -and ($OkW -notcontains (Sid $ace))) { Latch-Fail "$(Sid $ace) can write $p" }
    }
}

# ---- the LIVE gate (reads only the forge repo, never the guard tree) ----
$r = G @('-C', $F, 'merge-base', '--is-ancestor', $SHA, $LIVE)
if ($r.rc -eq 1) { Emit 'WAIT' "forge LIVE does not contain $($SHA.Substring(0,10)) yet"; exit 0 }
if ($r.rc -ne 0) { Emit 'WAIT' "forge ancestry check rc $($r.rc): $($r.out)"; exit 0 }

# ---- MF1: every trust check on the guard tree, before any git call in it ----
$bad = @()
foreach ($ace in (Get-Acl -LiteralPath (Join-Path $Root 'guard\adopt')).Access) {
    if ("$($ace.AccessControlType)" -ne 'Allow') { continue }
    if (@('S-1-5-32-544', 'S-1-5-18') -notcontains (Sid $ace)) { $bad += "guard\adopt grants $(Sid $ace)" }
}
$qr = (New-Object Security.Principal.NTAccount('quantrun')).Translate([Security.Principal.SecurityIdentifier]).Value
foreach ($p in @((Join-Path $T '.git\config'), (Join-Path $T '.git\hooks'))) {
    if (-not (Test-Path -LiteralPath $p)) { $bad += "$p missing"; continue }
    $deny = @((Get-Acl -LiteralPath $p).Access | Where-Object { "$($_.AccessControlType)" -eq 'Deny' -and (Sid $_) -eq $qr })
    if ($deny.Count -eq 0) { $bad += "$p does not deny quantrun" }
}
$cfgPath = Join-Path $T '.git\config'
if (Test-Path -LiteralPath $cfgPath) {
    $cfgText = [IO.File]::ReadAllText($cfgPath)
    foreach ($pat in @('(?im)^\s*\[\s*filter\b', '(?im)^\s*\[\s*include(if)?\b', '(?im)^\s*fsmonitor\s*=', '(?im)^\s*sshcommand\s*=', '(?im)^\s*hookspath\s*=', '(?im)^\s*\[\s*core\s*\][^\[]*\b(fsmonitor|sshcommand|hookspath|editor|pager)\s*=')) {
        if ($cfgText -match $pat) { $bad += ".git\config matches $pat" }
    }
}
if (Test-Path -LiteralPath (Join-Path $T '.gitattributes')) {
    if ([IO.File]::ReadAllText((Join-Path $T '.gitattributes')) -match '(?i)\bfilter\s*=') { $bad += 'tree .gitattributes names a filter' }
}
if ($bad.Count) { Latch-Fail ('pre-check (tree untouched): ' + ($bad -join '; ')) }

# ---- S1: the tree must be exactly at r24, or already at the target ----
$prev = (G @('-C', $T, 'rev-parse', 'HEAD')).out
if ($prev -eq $SHA) { New-Item -ItemType File -Force -Path $Done | Out-Null; Emit 'DONE' 'guard tree already at the target'; exit 0 }
if ($prev -ne $OLD) { Latch-Fail "guard tree HEAD is '$prev', not r24 $OLD; not touched" }

# ---- the C4 step ----
function Roll-Back([string] $why) {
    $rb = G @('-C', $T, 'checkout', '-q', '--detach', $OLD)
    $now = (G @('-C', $T, 'rev-parse', 'HEAD')).out
    Latch-Fail "$why; rolled back to r24" @{ rollback_rc = $rb.rc; head_after_rollback = $now }
}
$r = G @('-C', $T, 'fetch', '-q', $F, $SHA)
if ($r.rc -ne 0) { Latch-Fail "fetch rc $($r.rc): $($r.out) (tree still at r24)" }
$r = G @('-C', $T, 'checkout', '-q', '--detach', $SHA)
if ($r.rc -ne 0) { Roll-Back "checkout rc $($r.rc): $($r.out)" }

# ---- post-checks ----
$bad = @()
if ((G @('-C', $T, 'rev-parse', 'HEAD')).out -ne $SHA) { $bad += 'HEAD is not the target' }
if ((G @('-C', $T, 'status', '--porcelain')).out) { $bad += 'tree not clean' }
if ((G @('-C', $F, 'merge-base', '--is-ancestor', $SHA, $LIVE)).rc -ne 0) { $bad += 'target not in LIVE (lock 2)' }
foreach ($ace in (Get-Acl -LiteralPath (Join-Path $Root 'guard\adopt')).Access) {
    if ("$($ace.AccessControlType)" -ne 'Allow') { continue }
    if (@('S-1-5-32-544', 'S-1-5-18') -notcontains (Sid $ace)) { $bad += "guard\adopt grants $(Sid $ace)" }
}
foreach ($p in @((Join-Path $T '.git\config'), (Join-Path $T '.git\hooks'))) {
    $deny = @((Get-Acl -LiteralPath $p).Access | Where-Object { "$($_.AccessControlType)" -eq 'Deny' -and (Sid $_) -eq $qr })
    if ($deny.Count -eq 0) { $bad += "$p no longer denies quantrun" }
}
if ($bad.Count) { Roll-Back ('post-check: ' + ($bad -join '; ')) }
New-Item -ItemType File -Force -Path $Done | Out-Null
Emit 'DONE' "guard tree $OLD -> $SHA; every pre- and post-check passes"
exit 0
