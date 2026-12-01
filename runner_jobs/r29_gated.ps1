# r29_gated.ps1 -- runner job 1: the Audit 19:39Z single sitting, as one pinned script.
# Run ELEVATED (by the admin box Claude's claude_jobs loop, or the elevated RC session).
# (a) checks the pinned sha256 of FINAL_R29.ps1 and dryrun_r29.ps1 and every SHA256SUMS line in
#     C:\Users\Administrator\final_r29_dry; (b) runs the dry run NON-elevated (runas /trustlevel:0x20000)
#     and waits for its trace; (c) runs FINAL_R29.ps1 elevated ONLY if the trace's last line is exactly
#     the PASS line, lint shows parse errors 0 and case-colliding variables 0, and no line holds
#     "unexpected forge call"; (d) on any FAIL it stops and runs nothing; never edits a file.
$ErrorActionPreference = 'Stop'
$D = 'C:\Users\Administrator\final_r29_dry'
$PinR29 = '1f2658f1747741e7abf0e3c0e46046128257d11ee7492acd7496314fadce4ff7'
$PinDry = 'b04a268f807172f0ec0b8d265c03a50eab01cf7274465e47c093b116c4380762'
$PassLine = 'DRY: DRYRUN RESULT: PASS (every step ran to DONE against mocks)'
function Sha([string] $p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Out([string] $m) { Write-Output ("{0}  {1}" -f (Get-Date).ToUniversalTime().ToString('s'), $m) }
$id = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Out 'FAIL: not elevated'; exit 2 }
# (a)
if ((Sha (Join-Path $D 'FINAL_R29.ps1')) -ne $PinR29) { Out 'FAIL: FINAL_R29.ps1 sha mismatch'; exit 3 }
if ((Sha (Join-Path $D 'dryrun_r29.ps1')) -ne $PinDry) { Out 'FAIL: dryrun_r29.ps1 sha mismatch'; exit 3 }
foreach ($l in [IO.File]::ReadAllLines((Join-Path $D 'SHA256SUMS'))) {
    if ($l -notmatch '^([0-9a-f]{64})  \./(.+)$') { continue }
    $f = Join-Path $D ($Matches[2] -replace '/', '\')
    if (-not (Test-Path -LiteralPath $f)) { Out "FAIL: pinned input missing: $($Matches[2])"; exit 3 }
    if ((Sha $f) -ne $Matches[1]) { Out "FAIL: pinned input sha mismatch: $($Matches[2])"; exit 3 }
}
Out 'a ok: R29, dry run and every pinned input match'
# (b) the dry run, non-elevated
$trace = Join-Path $D 'dryrun\trace.txt'
if (Test-Path -LiteralPath $trace) { Remove-Item -LiteralPath $trace -Force }
$t0 = Get-Date
$cmd = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Set-Location -LiteralPath ''' + $D + '''; & ''' + (Join-Path $D 'dryrun_r29.ps1') + '''"'
& runas.exe /trustlevel:0x20000 $cmd | Out-Null
$deadline = $t0.AddMinutes(15)
while (-not (Test-Path -LiteralPath $trace) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 5 }
if (-not (Test-Path -LiteralPath $trace)) { Out 'FAIL: dry run wrote no trace within 15 min; R29 not run'; exit 4 }
Start-Sleep -Seconds 2
$lines = @([IO.File]::ReadAllLines($trace) | ForEach-Object { "DRY: $_" })
$lines | ForEach-Object { Write-Output $_ }
$okLast  = ($lines.Count -gt 0) -and ($lines[-1] -ceq $PassLine)
$okParse = [bool]($lines | Where-Object { $_ -ceq 'DRY: lint: parse errors 0' })
$okColl  = [bool]($lines | Where-Object { $_ -like 'DRY: lint: case-colliding variables 0*' })
$bad     = [bool]($lines | Where-Object { $_ -like '*unexpected forge call*' })
if (-not ($okLast -and $okParse -and $okColl -and -not $bad)) { Out "FAIL: dry run gate (pass=$okLast parse0=$okParse coll0=$okColl unexpected=$bad); R29 not run"; exit 5 }
Out 'b ok: dry run PASS, lint clean'
# (c) the real run, elevated, from the same folder
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $D 'FINAL_R29.ps1')
$rc = $LASTEXITCODE
Out "c: FINAL_R29 exit $rc"
$log = 'C:\ProgramData\QuantBox\final_r29.log'
if (Test-Path -LiteralPath $log) { [IO.File]::ReadAllLines($log) | Select-Object -Last 40 | ForEach-Object { Write-Output "LOG: $_" } }
exit $rc
