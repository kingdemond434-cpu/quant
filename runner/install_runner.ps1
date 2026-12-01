# install_runner.ps1 -- one-time, ELEVATED: installs QuantGuard-Runner (Audit B 12-01 18:15Z; second read 22:09Z;
# owner delegation zuck 12-01 19:43:18Z). Pinned: runner.ps1 sha256 below, read from this script's own folder.
#  0. pre-checks, all before any write: elevation; runner.ps1 pin; forge\loop.json readable and its rules_log under
#     C:\ProgramData\QuantBox\forge\; owner and write ACEs of C:\ProgramData\QuantBox and C:\Users\Administrator
#     allow no rename/re-ACL by anyone but Administrators/SYSTEM(/Administrator, TrustedInstaller).
#  1. C:\ProgramData\QuantBox\runner created with inheritance off, only Administrators + SYSTEM, empty after the ACL.
#     If it exists while the task does not (a failed earlier attempt), it is removed and recreated, but only if it is a
#     real directory tree with no reparse point anywhere and owned by Administrators/SYSTEM; if the task exists,
#     the installer stops (never overwrites a live runner).
#  2. runner.ps1 + runner.sha256 copied in, re-hashed.
#  3. C:\Users\Administrator\claude_jobs (inbox/outbox/done): owner and write only Administrator/Administrators/SYSTEM.
#  4. Task QuantGuard-Runner: SYSTEM, Highest, full-path powershell.exe, every 5 min, IgnoreNew, 70 min; read back
#     (principal, run level, execute, arguments, repetition, enabled). Then a RUNNER_INSTALL rules-change row.
$ErrorActionPreference = 'Stop'
$PinRunner = '0dff01b3cb821f5f7b1f8b2b728854afc457498090aae0833cf86d95febbd8cc'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = 'C:\ProgramData\QuantBox'
$Me   = Join-Path $Root 'runner'
$Ch   = 'C:\Users\Administrator\claude_jobs'
$Log  = Join-Path $Root 'install_runner.log'
$PS   = Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe'
$Task = 'QuantGuard-Runner'
function Say([string] $m) { $l = '{0}  {1}' -f (Get-Date).ToUniversalTime().ToString('s'), $m; Add-Content -LiteralPath $Log -Value $l; $l }
function Stop-Here([string] $m) { Say "STOPPED: $m"; exit 1 }
function Sha([string] $p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Sid($ref) { $ref.Translate([Security.Principal.SecurityIdentifier]).Value }
$F = [Security.AccessControl.FileSystemRights]
$pm = [int]($F::ChangePermissions -bor $F::TakeOwnership -bor $F::Delete -bor $F::DeleteSubdirectoriesAndFiles)
$wr = [int]($F::WriteData -bor $F::AppendData -bor $F::ChangePermissions -bor $F::TakeOwnership -bor $F::Delete -bor $F::DeleteSubdirectoriesAndFiles)
function Guard([string] $p, [string[]] $ok, [int] $mask) {
    $a = Get-Acl -LiteralPath $p
    $o = Sid ($a.GetOwner([Security.Principal.SecurityIdentifier]))
    if ($ok -notcontains $o) { return "owner $o of $p" }
    foreach ($r in $a.Access) {
        if ("$($r.AccessControlType)" -ne 'Allow') { continue }
        if ([int]$r.PropagationFlags -band [int][Security.AccessControl.PropagationFlags]::InheritOnly) { continue }
        $s = Sid $r.IdentityReference
        if ((([int]$r.FileSystemRights) -band $mask) -and ($ok -notcontains $s)) { return "$s can change $p" }
    }
    $null
}
# 0
$id = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated' }
$src = Join-Path $Here 'runner.ps1'
if ((Sha $src) -ne $PinRunner) { Stop-Here 'runner.ps1 beside this script is not the pinned bytes' }
$cfg = Get-Content -Raw -LiteralPath (Join-Path $Root 'forge\loop.json') | ConvertFrom-Json
$rl = "$($cfg.rules_log)".Trim()
$rlFull = ''; try { $rlFull = [IO.Path]::GetFullPath($rl) } catch { }
if (-not $rlFull.ToLowerInvariant().StartsWith((Join-Path $Root 'forge\').ToLowerInvariant())) { Stop-Here "rules_log '$rl' is not under $Root\forge" }
$adminSid = Sid (New-Object Security.Principal.NTAccount('Administrator'))
$TI = 'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464'
$okSys = @('S-1-5-32-544', 'S-1-5-18', $TI)
$okCh  = @('S-1-5-32-544', 'S-1-5-18', $adminSid)
$g = Guard $Root $okSys $pm; if ($g) { Stop-Here "0: $g" }
$g = Guard (Split-Path -Parent $Ch) $okCh $pm; if ($g) { Stop-Here "0: $g" }
Say '0 done: pins, loop.json, rules_log path and parent folders checked'
# 1
Import-Module ScheduledTasks
if (Get-ScheduledTask -TaskName $Task -ErrorAction SilentlyContinue) { Stop-Here "$Task already registered: not overwriting a live runner" }
if (Test-Path -LiteralPath $Me) {
    # a leftover is removed only if it is a real directory tree: no reparse point on it or any descendant
    # (a planted junction would make a recursive delete follow it), owned by Administrators or SYSTEM
    $top = Get-Item -LiteralPath $Me -Force
    if (-not $top.PSIsContainer) { Stop-Here "1: $Me exists and is not a directory; nothing removed" }
    $rp = [IO.FileAttributes]::ReparsePoint
    $all = @($top) + @(Get-ChildItem -LiteralPath $Me -Recurse -Force)
    foreach ($it in $all) { if ($it.Attributes -band $rp) { Stop-Here "1: $($it.FullName) is a reparse point; nothing removed" } }
    $ow = Sid ((Get-Acl -LiteralPath $Me).GetOwner([Security.Principal.SecurityIdentifier]))
    if (@('S-1-5-32-544', 'S-1-5-18') -notcontains $ow) { Stop-Here "1: $Me is owned by $ow; nothing removed" }
    Remove-Item -LiteralPath $Me -Recurse -Force
    Say "1: removed $Me left by an earlier failed install (no task was registered; no reparse points; owner $ow)"
}
$null = New-Item -ItemType Directory -Path $Me
& icacls $Me /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $Me failed ($LASTEXITCODE)" }
& icacls $Me /setowner '*S-1-5-32-544' | Out-Null
if (@(Get-ChildItem -LiteralPath $Me -Force).Count) { Stop-Here "$Me not empty after creation" }
$g = Guard $Me @('S-1-5-32-544', 'S-1-5-18') $wr; if ($g) { Stop-Here "1: $g" }
Say "1 done: $Me Admins/SYSTEM only, owner Administrators, empty"
# 2
$dst = Join-Path $Me 'runner.ps1'
[IO.File]::WriteAllBytes($dst, [IO.File]::ReadAllBytes($src))
[IO.File]::WriteAllText((Join-Path $Me 'runner.sha256'), $PinRunner)
if ((Sha $dst) -ne $PinRunner) { Stop-Here 'installed runner.ps1 hash mismatch' }
Say "2 done: runner.ps1 + runner.sha256 installed, sha256 $PinRunner"
# 3
foreach ($d in @('inbox', 'outbox', 'done')) { $null = New-Item -ItemType Directory -Force -Path (Join-Path $Ch $d) }
foreach ($p in @($Ch, (Join-Path $Ch 'inbox'), (Join-Path $Ch 'outbox'), (Join-Path $Ch 'done'))) { $g = Guard $p $okCh $wr; if ($g) { Stop-Here "3: $g" } }
Say '3 done: the job channel is owned and writable only by Administrator, Administrators and SYSTEM'
# 4
$act = New-ScheduledTaskAction -Execute $PS -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$dst`""
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$set = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 70) -StartWhenAvailable
Register-ScheduledTask -TaskName $Task -Action $act -Trigger $trg -Settings $set -User 'SYSTEM' -RunLevel Highest -Force | Out-Null
$t = Get-ScheduledTask -TaskName $Task
$a = @($t.Actions)[0]; $rep = "$(@($t.Triggers)[0].Repetition.Interval)"
$bad = @()
if ("$($t.Principal.UserId)" -notmatch 'SYSTEM') { $bad += "principal $($t.Principal.UserId)" }
if ("$($t.Principal.RunLevel)" -ne 'Highest') { $bad += "runlevel $($t.Principal.RunLevel)" }
if ("$($a.Execute)" -ne $PS) { $bad += "execute $($a.Execute)" }
if ("$($a.Arguments)" -notlike "*`"$dst`"*") { $bad += 'arguments' }
if ($rep -ne 'PT5M') { $bad += "repetition $rep" }
if ("$($t.State)" -eq 'Disabled') { $bad += 'disabled' }
if ($bad.Count) { Unregister-ScheduledTask -TaskName $Task -Confirm:$false; Stop-Here "4: task read-back mismatch ($($bad -join ', ')); task removed" }
Say "4 done: $Task as $($t.Principal.UserId) $($t.Principal.RunLevel), every 5 min, state $($t.State)"
Add-Content -LiteralPath $rlFull -Encoding UTF8 -Value (@{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; class = 'RUNNER_INSTALL'; runner_sha256 = $PinRunner
    by = 'install_runner (zuck delegation 12-01 19:43:18Z)'; audit = 'Audit B 12-01 18:15Z + CLEAR and second read at this sha' } | ConvertTo-Json -Compress)
Say 'DONE: QuantGuard-Runner installed'
exit 0
