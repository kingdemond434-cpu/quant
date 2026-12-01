# install_runner.ps1 -- one-time, ELEVATED: installs QuantGuard-Runner (Audit B, 12-01 18:15Z; owner delegation
# zuck 12-01 19:43:18Z). Pinned: runner.ps1 sha256 below, read from this script's own folder.
#  1. C:\ProgramData\QuantBox\runner created fresh with inheritance off and only Administrators + SYSTEM;
#     verified empty after the ACL, the ACL post-checked.
#  2. runner.ps1 copied in, re-hashed against the pin.
#  3. C:\Users\Administrator\claude_jobs (inbox/outbox/done) checked: write only Administrator/Administrators/SYSTEM.
#  4. Task QuantGuard-Runner: SYSTEM, highest, every 5 min, IgnoreNew, 70-min limit; read back.
# Writes a RUNNER_INSTALL row to the forge rules-change log. Touches nothing else.
$ErrorActionPreference = 'Stop'
$PinRunner = 'af54f457356f94a222aad14930e9bbb4ac83ccc1b5fc09e0e5e8b6ff5169af12'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Me   = 'C:\ProgramData\QuantBox\runner'
$Ch   = 'C:\Users\Administrator\claude_jobs'
$Log  = 'C:\ProgramData\QuantBox\install_runner.log'
function Say([string] $m) { $l = '{0}  {1}' -f (Get-Date).ToUniversalTime().ToString('s'), $m; Add-Content -LiteralPath $Log -Value $l; $l }
function Stop-Here([string] $m) { Say "STOPPED: $m"; exit 1 }
function Sha([string] $p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
$id = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated' }
$src = Join-Path $Here 'runner.ps1'
if ((Sha $src) -ne $PinRunner) { Stop-Here 'runner.ps1 beside this script is not the pinned bytes' }
# 1
if (Test-Path -LiteralPath $Me) { Stop-Here "$Me already exists: not overwriting an existing runner" }
$null = New-Item -ItemType Directory -Path $Me
& icacls $Me /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $Me failed ($LASTEXITCODE)" }
if (@(Get-ChildItem -LiteralPath $Me -Force).Count) { Stop-Here "$Me not empty after creation" }
foreach ($r in (Get-Acl -LiteralPath $Me).Access) {
    if ("$($r.AccessControlType)" -ne 'Allow') { continue }
    $sid = $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
    if (@('S-1-5-32-544', 'S-1-5-18') -notcontains $sid) { Stop-Here "$Me grants $sid" }
}
Say "1 done: $Me Admins/SYSTEM only, empty"
# 2
$dst = Join-Path $Me 'runner.ps1'
[IO.File]::WriteAllBytes($dst, [IO.File]::ReadAllBytes($src))
if ((Sha $dst) -ne $PinRunner) { Stop-Here 'installed runner.ps1 hash mismatch' }
Say "2 done: runner.ps1 installed, sha256 $PinRunner"
# 3
foreach ($d in @('inbox', 'outbox', 'done')) { $null = New-Item -ItemType Directory -Force -Path (Join-Path $Ch $d) }
$adminSid = (New-Object Security.Principal.NTAccount('Administrator')).Translate([Security.Principal.SecurityIdentifier]).Value
$wr = [int]([Security.AccessControl.FileSystemRights]::WriteData -bor [Security.AccessControl.FileSystemRights]::AppendData -bor [Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership -bor [Security.AccessControl.FileSystemRights]::Delete)
foreach ($p in @($Ch, (Join-Path $Ch 'inbox'))) {
    foreach ($r in (Get-Acl -LiteralPath $p).Access) {
        if ("$($r.AccessControlType)" -ne 'Allow') { continue }
        $sid = $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
        if ((([int]$r.FileSystemRights) -band $wr) -and (@('S-1-5-32-544', 'S-1-5-18', $adminSid) -notcontains $sid)) { Stop-Here "$sid can write $p" }
    }
}
Say '3 done: the job channel is writable only by Administrator, Administrators and SYSTEM'
# 4
Import-Module ScheduledTasks
$act = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$dst`""
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$set = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 70) -StartWhenAvailable
Register-ScheduledTask -TaskName 'QuantGuard-Runner' -Action $act -Trigger $trg -Settings $set -User 'SYSTEM' -RunLevel Highest -Force | Out-Null
$t = Get-ScheduledTask -TaskName 'QuantGuard-Runner'
$a = @($t.Actions)[0]
if ("$($t.Principal.UserId)" -notmatch 'SYSTEM' -or "$($a.Arguments)" -notlike "*$dst*") { Stop-Here 'task read-back does not match' }
Say "4 done: QuantGuard-Runner as $($t.Principal.UserId) every 5 min, state $($t.State)"
$cfg = Get-Content -Raw -LiteralPath 'C:\ProgramData\QuantBox\forge\loop.json' | ConvertFrom-Json
$rl = "$($cfg.rules_log)".Trim()
if ($rl) {
    Add-Content -LiteralPath $rl -Encoding UTF8 -Value (@{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; class = 'RUNNER_INSTALL'; runner_sha256 = $PinRunner
        by = 'install_runner (zuck delegation 12-01 19:43:18Z)'; audit = 'Audit B 12-01 18:15Z + CLEAR at this sha' } | ConvertTo-Json -Compress)
}
Say 'DONE: QuantGuard-Runner installed'
exit 0
