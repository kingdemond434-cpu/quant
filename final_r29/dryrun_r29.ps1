# dryrun_r29.ps1 -- end-to-end DRY RUN of FINAL_R29.ps1 on the box, non-elevated, nothing live touched.
# Usage (from the folder holding FINAL_R29.ps1 and its inputs):
#   powershell -NoProfile -ExecutionPolicy Bypass -File dryrun_r29.ps1
# What it does:
#   1. LINT: PS 5.1 parse errors; any variable name used in two letter-cases (PowerShell names ignore
#      case, which is how $pr overwrote $PR on 12-01); PSScriptAnalyzer if the module is installed.
#   2. Builds a copy of FINAL_R29.ps1 in .\dryrun\ where every WRITE target is redirected into
#      .\dryrun\sandbox (each substitution must apply exactly once, or the dry run aborts), and the
#      elevation check is skipped.
#   3. Runs that copy with mocks: Invoke-RestMethod (validates every URI exactly and returns canned
#      forge answers), gitea.exe, icacls, Register/Start-ScheduledTask, Get-Content of any token
#      (never read), Get-Acl (synthetic Admins/SYSTEM ACL for sandbox paths; quantgate ACEs filtered
#      on the token and inbox folders to stand for step 6's removal), and the nested FINAL_R28 run
#      (never launched). Reads of real inputs are real.
#   4. Prints the trace: every Say line, every mocked call, and the exit code.
# It reads no secret, writes only under .\dryrun, and starts, stops or changes nothing.
$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Src  = Join-Path $Here 'FINAL_R29.ps1'
$DR   = Join-Path $Here 'dryrun'
$SB   = Join-Path $DR 'sandbox'
if (Test-Path -LiteralPath $DR) { Remove-Item -LiteralPath $DR -Recurse -Force }
$null = New-Item -ItemType Directory -Force -Path $SB
$global:DryTrace = New-Object Collections.Generic.List[string]
function global:T([string] $m) { $global:DryTrace.Add($m); Write-Host "DRY: $m" }

# ---- 1. lint ----
$text = [IO.File]::ReadAllText($Src)
$toks = $null; $errs = $null
$null = [Management.Automation.Language.Parser]::ParseInput($text, [ref]$toks, [ref]$errs)
T "lint: parse errors $($errs.Count)"
foreach ($e in $errs) { T "lint: PARSE $($e.Extent.StartLineNumber): $($e.Message)" }
$byLower = @{}
foreach ($tk in $toks) {
    if ($tk.Kind -ne 'Variable') { continue }
    $n = $tk.Name; if ($n -match '^(env|script|global|using):') { continue }
    $k = $n.ToLowerInvariant(); if (-not $byLower.ContainsKey($k)) { $byLower[$k] = @{} }
    $byLower[$k][$n] = 1
}
$coll = @($byLower.Keys | Where-Object { $byLower[$_].Count -gt 1 } | ForEach-Object { ($byLower[$_].Keys | Sort-Object) -join '/' })
T "lint: case-colliding variables $($coll.Count) $($coll -join ', ')"
if (Get-Module -ListAvailable -Name PSScriptAnalyzer) {
    $pa = @(Invoke-ScriptAnalyzer -Path $Src -Severity Error, Warning)
    T "lint: PSScriptAnalyzer findings $($pa.Count)"
    foreach ($f in $pa) { T "lint: PSSA $($f.Severity) $($f.RuleName) line $($f.Line): $($f.Message)" }
} else { T 'lint: PSScriptAnalyzer not installed (not installed by this dry run)' }
if ($errs.Count -or $coll.Count) { T 'DRYRUN RESULT: FAIL (lint)'; exit 1 }

# ---- 2. the redirected copy ----
$sbq = $SB.Replace("'", "''")
$subs = [ordered]@{
    "if (-not `$id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated: run as administrator' }" = "T 'dry: elevation check skipped'"
    "`$Log    = Join-Path `$Root 'final_r29.log'" = "`$Log    = Join-Path '$sbq' 'final_r29.log'"
    "`$DLV    = 'C:\opt\bridge\quant\drop_local\verdicts'" = "`$DLV    = Join-Path '$sbq' 'drop_local_verdicts'"
    "`$Switch = 'C:\opt\quant\desks\mt5\data\PROBE_TIER_OFF'" = "`$Switch = Join-Path '$sbq' 'PROBE_TIER_OFF'"
    "`$PSDir  = Join-Path `$Root 'probe_switch'" = "`$PSDir  = Join-Path '$sbq' 'probe_switch'"
    "`$Outbox = 'C:\ProgramData\QuantBox\state-outbox'" = "`$Outbox = Join-Path '$sbq' 'state-outbox'"
    "`$rulesLog = `"`$(`$cfg.rules_log)`".Trim()" = "`$rulesLog = Join-Path '$sbq' 'rules_changes.jsonl'"
    "`$data = Join-Path `$Root 'probe_switch_data'" = "`$data = Join-Path '$sbq' 'probe_switch_data'"
    "`$Bak = Join-Path `$Root 'acl_backup'" = "`$Bak = Join-Path '$sbq' 'acl_backup'"
    "`$GRDir = Join-Path `$Root 'guard_refresh'" = "`$GRDir = Join-Path '$sbq' 'guard_refresh'"
    "`$grd = Join-Path `$Root 'guard_refresh_data'" = "`$grd = Join-Path '$sbq' 'guard_refresh_data'"
    "`$all = @(& `$Bin --config `$Ini --work-path `$Forge @a 2>&1)" = "`$all = @(Mock-Gitea @a)"
    "`$Here   = Split-Path -Parent `$MyInvocation.MyCommand.Path" = "`$Here   = '$($Here.Replace("'", "''"))'"
    "& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path `$Here 'final_r28\FINAL_R28.ps1')" = "T 'mock FINAL_R28 (not run)'; `$global:LASTEXITCODE = 0"
}
$copy = $text
foreach ($k in $subs.Keys) {
    $n = ([regex]::Matches($copy, [regex]::Escape($k))).Count
    if ($n -ne 1) { T "DRYRUN RESULT: FAIL (harness: substitution matched $n times: $k)"; exit 1 }
    $copy = $copy.Replace($k, $subs[$k])
}
$CopyPath = Join-Path $DR 'FINAL_R29.dryrun.ps1'
[IO.File]::WriteAllText($CopyPath, $copy, (New-Object Text.UTF8Encoding($false)))
T "copy: $($subs.Count) substitutions applied once each"

# ---- 3. mocks ----
# Register-/Start-ScheduledTask are CDXML module functions: an auto-import of ScheduledTasks during the run
# (e.g. on New-ScheduledTaskAction) would overwrite same-named global mocks, and on 12-01 19:59Z an elevated
# dry run registered real SYSTEM tasks that way. So the module is imported FIRST, and every mocked name is
# asserted to resolve to its mock (a global function from no module) before anything runs, and again after.
Import-Module ScheduledTasks -ErrorAction Stop
$global:DrySB = $SB
$global:DryHead = '34d751ad438ae5659ee8a5cad57e04faf98e595d'
$global:DryLine = "AUTHORIZE TRUST $global:DryHead"
function global:InSandbox([string] $p) { return ([IO.Path]::GetFullPath($p)).StartsWith([IO.Path]::GetFullPath($global:DrySB), [StringComparison]::OrdinalIgnoreCase) }
function global:Invoke-RestMethod {
    param([switch] $UseBasicParsing, [string] $Method = 'GET', [string] $Uri, $Headers, [string] $ContentType, $Body)
    $path = ([Uri]$Uri).PathAndQuery
    T "mock Invoke-RestMethod $Method $path"
    if ($Method -eq 'GET' -and $path -eq '/api/v1/repos/quant/quant/pulls/158') {
        return [pscustomobject]@{ id = 158; number = 158; state = 'open'; comments = 1; head = [pscustomobject]@{ sha = $global:DryHead } } }
    if ($Method -eq 'GET' -and $path -match '^/api/v1/repos/quant/quant/issues/158/comments\?page=\d+&limit=50$') { return @() }
    if ($Method -eq 'POST' -and $path -eq '/api/v1/repos/quant/quant/issues/158/comments') {
        $b = $Body | ConvertFrom-Json
        if ("$($b.body)" -ne $global:DryLine) { throw "DRY: posted body is not the exact line: $($b.body)" }
        return [pscustomobject]@{ id = 999999; body = $b.body; user = [pscustomobject]@{ login = 'quant-admin' } } }
    throw "DRY: unexpected forge call $Method $path"
}
function global:Mock-Gitea { T "mock gitea.exe $(($args | ForEach-Object { if ($_ -like '--password*' -or $_.Length -ge 24) { '<secret>' } else { "$_" } }) -join ' ')"; $global:LASTEXITCODE = 0; return @() }
function global:icacls {
    $a = @($args | ForEach-Object { "$_" }); T "mock icacls $($a -join ' ')"
    $i = [array]::IndexOf($a, '/save'); if ($i -ge 0) { [IO.File]::WriteAllText($a[$i + 1], 'DRYRUN ACL BACKUP') }
    $global:LASTEXITCODE = 0
}
function global:Register-ScheduledTask { param($TaskName, $Action, $Trigger, $Settings, $User, $RunLevel, [switch] $Force) T "mock Register-ScheduledTask $TaskName as $User/$RunLevel :: $($Action.Execute) $($Action.Arguments)"; return [pscustomobject]@{ TaskName = $TaskName } }
function global:Start-ScheduledTask { param($TaskName) T "mock Start-ScheduledTask $TaskName" }
function global:Get-Content {
    param([string] $LiteralPath, [switch] $Raw, [int] $TotalCount = -1)
    if ($LiteralPath -like '*.token') { T "mock Get-Content $(Split-Path -Leaf $LiteralPath) (token not read)"; return 'DRYRUN-NOT-A-TOKEN' }
    if ($Raw) { return Microsoft.PowerShell.Management\Get-Content -Raw -LiteralPath $LiteralPath }
    if ($TotalCount -ge 0) { return Microsoft.PowerShell.Management\Get-Content -LiteralPath $LiteralPath -TotalCount $TotalCount }
    return Microsoft.PowerShell.Management\Get-Content -LiteralPath $LiteralPath
}
$global:DryQG = (New-Object Security.Principal.NTAccount('quantgate')).Translate([Security.Principal.SecurityIdentifier]).Value
function global:Get-Acl {
    param([string] $LiteralPath)
    if (InSandbox $LiteralPath) {
        $r1 = New-Object Security.AccessControl.FileSystemAccessRule((New-Object Security.Principal.SecurityIdentifier 'S-1-5-32-544'), 'FullControl', 'Allow')
        $r2 = New-Object Security.AccessControl.FileSystemAccessRule((New-Object Security.Principal.SecurityIdentifier 'S-1-5-18'), 'FullControl', 'Allow')
        return [pscustomobject]@{ Access = @($r1, $r2) }
    }
    $real = Microsoft.PowerShell.Security\Get-Acl -LiteralPath $LiteralPath
    if ($LiteralPath -like '*\box-tokens*' -or $LiteralPath -like '*\inbox\verdicts*') {
        $kept = @($real.Access | Where-Object { $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -ne $global:DryQG })
        return [pscustomobject]@{ Access = $kept }
    }
    return $real
}

$global:DryMocked = @('Invoke-RestMethod', 'Mock-Gitea', 'icacls', 'Register-ScheduledTask', 'Start-ScheduledTask', 'Get-Content', 'Get-Acl')
function global:Assert-Mocks([string] $when) {
    foreach ($n in $global:DryMocked) {
        $c = Get-Command -Name $n -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $c -or "$($c.CommandType)" -ne 'Function' -or "$($c.ModuleName)" -ne '') {
            T "DRYRUN RESULT: FAIL (harness: $n resolves to $($c.CommandType) from module '$($c.ModuleName)' $when, not the mock)"; exit 1
        }
    }
    T "mocks: all $($global:DryMocked.Count) mocked names resolve to their mocks ($when)"
}
Assert-Mocks 'before the run'

# ---- 4. run ----
T 'run: start'
$rc = 0
try { & $CopyPath; $rc = $LASTEXITCODE } catch { T "run: THREW $($_.Exception.Message)"; $rc = 99 }
T "run: exit $rc"
Assert-Mocks 'after the run'
$logf = Join-Path $SB 'final_r29.log'
if (Test-Path -LiteralPath $logf) { foreach ($l in [IO.File]::ReadAllLines($logf)) { T "log: $l" } }
$ok = ($rc -eq 0) -and (Test-Path -LiteralPath $logf) -and ([IO.File]::ReadAllText($logf) -match 'DONE: switch in place')
T ("DRYRUN RESULT: " + $(if ($ok) { 'PASS (every step ran to DONE against mocks)' } else { 'FAIL' }))
[IO.File]::WriteAllLines((Join-Path $DR 'trace.txt'), $global:DryTrace)
if ($ok) { exit 0 } else { exit 1 }
