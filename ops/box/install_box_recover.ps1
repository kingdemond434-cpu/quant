# INSTALL Quant-BoxRecover: the box's last-resort self-recovery task (2026-12-29).
#
# What it registers: ONE task, Quant-BoxRecover, as SYSTEM, at startup and every 5 minutes, running
# a COPY of ops\box\box_recover.ps1 (+ box_recover.json) in C:\ProgramData\QuantBox\bin, so a
# branch switch in the checkout never changes the script that may reboot the machine. Re-run this
# installer to update the copy. The task is registered with schtasks.exe /XML, not the
# ScheduledTasks module, because that module rides on CIM and CIM has hung on this box.
#
# -RescueUrl https://<worker>.workers.dev  arms the off-box beat: writes recover\rescue.json
#   (admin-only) with that URL and a random token made HERE. The token never leaves the box except
#   as the Authorization header of the beat; the rescuer keeps only its hash (first beat claims it).
#   Re-running with -RescueUrl keeps the existing token unless -NewToken.
#
# Must run elevated (Administrator). Prints the first dry-run verdict at the end.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File ops\box\install_box_recover.ps1 [-RescueUrl <url>]
#
# Undo: schtasks /Delete /TN Quant-BoxRecover /F   (pause reboots only: create
#       C:\ProgramData\QuantBox\RECOVER_HOLD)
[CmdletBinding()]
param(
    [string] $RescueUrl = "",
    [switch] $NewToken,
    [string] $Root = "C:\ProgramData\QuantBox"
)
$ErrorActionPreference = "Stop"
$id = [Security.Principal.WindowsIdentity]::GetCurrent()
if (-not ([Security.Principal.WindowsPrincipal]$id).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "REFUSED: run this from an elevated (Administrator) PowerShell."; exit 2
}
$bin = Join-Path $Root "bin"
$dir = Join-Path $Root "recover"
foreach ($d in @($Root, $bin, $dir)) { $null = New-Item -ItemType Directory -Force -Path $d }
# SYSTEM runs what is in bin, so only Administrators and SYSTEM may write it.
& icacls.exe $bin /inheritance:r /grant:r "*S-1-5-18:(OI)(CI)F" "*S-1-5-32-544:(OI)(CI)F" "*S-1-5-32-545:(OI)(CI)RX" | Out-Null
& icacls.exe $dir /inheritance:r /grant:r "*S-1-5-18:(OI)(CI)F" "*S-1-5-32-544:(OI)(CI)F" "*S-1-5-32-545:(OI)(CI)RX" | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot "box_recover.ps1") -Destination (Join-Path $bin "box_recover.ps1") -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot "box_recover.json") -Destination (Join-Path $bin "box_recover.json") -Force
$sha = (Get-FileHash -LiteralPath (Join-Path $bin "box_recover.ps1") -Algorithm SHA256).Hash.ToLower()

if ($RescueUrl) {
    if ($RescueUrl -notmatch '^https://') { Write-Host "REFUSED: -RescueUrl must be https://"; exit 2 }
    $f = Join-Path $dir "rescue.json"
    $token = $null
    if ((Test-Path -LiteralPath $f) -and -not $NewToken) { try { $token = (Get-Content -LiteralPath $f -Raw | ConvertFrom-Json).token } catch { } }
    if (-not $token) {
        $bytes = New-Object byte[] 32
        [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
        $token = -join ($bytes | ForEach-Object { $_.ToString("x2") })
    }
    @{ url = $RescueUrl.TrimEnd('/'); token = $token } | ConvertTo-Json | Set-Content -LiteralPath $f -Encoding utf8
    # the token is a credential: Administrators + SYSTEM only, never Users
    & icacls.exe $f /inheritance:r /grant:r "*S-1-5-18:F" "*S-1-5-32-544:F" | Out-Null
    Write-Host "rescue beat armed: $($RescueUrl.TrimEnd('/'))/beat (token stored admin-only, not printed)"
}

$start = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss")
$script = Join-Path $bin "box_recover.ps1"
$xml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Last-resort box recovery: kicks dead tasks, reboots on memory/desktop/wedge with a budget, beats to the off-box rescuer. ops\box\box_recover.ps1 sha256 $sha</Description></RegistrationInfo>
  <Triggers>
    <BootTrigger><Enabled>true</Enabled><Delay>PT2M</Delay></BootTrigger>
    <TimeTrigger><StartBoundary>$start</StartBoundary><Enabled>true</Enabled>
      <Repetition><Interval>PT5M</Interval><StopAtDurationEnd>false</StopAtDurationEnd></Repetition></TimeTrigger>
  </Triggers>
  <Principals><Principal id="Author"><UserId>S-1-5-18</UserId><RunLevel>HighestAvailable</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <AllowHardTerminate>true</AllowHardTerminate>
    <ExecutionTimeLimit>PT10M</ExecutionTimeLimit>
    <Priority>4</Priority>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author"><Exec><Command>powershell.exe</Command>
    <Arguments>-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "$script" -Config "$(Join-Path $bin 'box_recover.json')" -Root "$Root"</Arguments></Exec></Actions>
</Task>
"@
$tmp = Join-Path $env:TEMP "Quant-BoxRecover.xml"
$xml | Set-Content -LiteralPath $tmp -Encoding Unicode
& schtasks.exe /Create /TN "Quant-BoxRecover" /XML $tmp /F | Out-Host
Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: schtasks /Create exit $LASTEXITCODE"; exit 1 }
Write-Host "Quant-BoxRecover registered (SYSTEM, boot + every 5 min), script sha256 $sha"

Write-Host "--- first pass, dry run (nothing kicked, rebooted or sent) ---"
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $script -Config (Join-Path $bin "box_recover.json") -Root $Root -DryRun |
    ConvertFrom-Json | Select-Object verdict, reasons, uptime_min, desktop, autologon, terminals, disk_free_gb | Format-List | Out-Host
& schtasks.exe /Run /TN "Quant-BoxRecover" | Out-Null
Write-Host "Started the first live pass. Status: $dir\status.json  Ledger: $dir\ledger.jsonl"
