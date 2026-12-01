# r29_gated.ps1 -- runner job 1: the Audit 19:39Z single sitting, as one pinned script.
# Run ELEVATED (by the admin box Claude's claude_jobs loop, or the elevated RC session).
# (a) checks the pinned sha256 of FINAL_R29.ps1 and dryrun_r29.ps1 and every SHA256SUMS line in
#     C:\Users\Administrator\final_r29_dry (SHA256SUMS itself pinned, every line strict), then copies
#     that pinned set into the Admins/SYSTEM-only C:\ProgramData\QuantBox\r29_run, post-checks its ACL
#     and re-verifies every sha there (R29 runs only from that copy); (b) runs the dry run elevated in a child process FROM THAT COPY (writes
#     sandboxed, live writers mocked) and waits for its trace; (c) runs FINAL_R29.ps1 elevated ONLY if the trace's last line is exactly
#     the PASS line, lint shows parse errors 0 and case-colliding variables 0, and no line holds
#     "unexpected forge call"; (d) on any FAIL it stops and runs nothing; never edits a file.
$ErrorActionPreference = 'Stop'
$D = 'C:\Users\Administrator\final_r29_dry'
$PinR29 = '1f2658f1747741e7abf0e3c0e46046128257d11ee7492acd7496314fadce4ff7'
$PinDry = 'b04a268f807172f0ec0b8d265c03a50eab01cf7274465e47c093b116c4380762'
$PinSums = '2277bccdef72c8c1b73ba36f12d144d632cb745687f02d03397f03a360ec8bc8'
$Run = 'C:\ProgramData\QuantBox\r29_run'
$PassLine = 'DRY: DRYRUN RESULT: PASS (every step ran to DONE against mocks)'
function Sha([string] $p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Out([string] $m) { Write-Output ("{0}  {1}" -f (Get-Date).ToUniversalTime().ToString('s'), $m) }
$id = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Out 'FAIL: not elevated'; exit 2 }
# (a)
if ((Sha (Join-Path $D 'FINAL_R29.ps1')) -ne $PinR29) { Out 'FAIL: FINAL_R29.ps1 sha mismatch'; exit 3 }
if ((Sha (Join-Path $D 'dryrun_r29.ps1')) -ne $PinDry) { Out 'FAIL: dryrun_r29.ps1 sha mismatch'; exit 3 }
$sumsPath = Join-Path $D 'SHA256SUMS'
$sumsBytes = [IO.File]::ReadAllBytes($sumsPath)
$h = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($sumsBytes)).Replace('-', '').ToLowerInvariant()
if ($h -ne $PinSums) { Out 'FAIL: SHA256SUMS sha mismatch'; exit 3 }
$set = New-Object Collections.Generic.List[object]
foreach ($l in ([Text.Encoding]::UTF8.GetString($sumsBytes) -split "`n")) {
    $l = $l.TrimEnd("`r"); if ($l -eq '') { continue }
    if ($l -notmatch '^([0-9a-f]{64})  \./([A-Za-z0-9_.\-/]+)$' -or $Matches[2] -match '\.\.') { Out "FAIL: SHA256SUMS line not in the strict form: $l"; exit 3 }
    $set.Add([pscustomobject]@{ sha = $Matches[1]; rel = ($Matches[2] -replace '/', '\') })
}
foreach ($e in $set) {
    $f = Join-Path $D $e.rel
    if (-not (Test-Path -LiteralPath $f)) { Out "FAIL: pinned input missing: $($e.rel)"; exit 3 }
    if ((Sha $f) -ne $e.sha) { Out "FAIL: pinned input sha mismatch: $($e.rel)"; exit 3 }
}
if (-not ($set | Where-Object { $_.rel -eq 'FINAL_R29.ps1' -and $_.sha -eq $PinR29 })) { Out 'FAIL: SHA256SUMS does not pin FINAL_R29 1f2658f1'; exit 3 }
# the run copy: Admins/SYSTEM only, so nothing at medium integrity can change it between check and use
if (Test-Path -LiteralPath $Run) { Remove-Item -LiteralPath $Run -Recurse -Force }
$null = New-Item -ItemType Directory -Force -Path $Run
& icacls $Run /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Out "FAIL: icacls on $Run ($LASTEXITCODE)"; exit 3 }
if (@(Get-ChildItem -LiteralPath $Run -Force).Count -ne 0) { Out "FAIL: $Run not empty after creation"; exit 3 }
$okSid = @('S-1-5-32-544', 'S-1-5-18')
foreach ($ace in (Get-Acl -LiteralPath $Run).Access) {
    if ($ace.AccessControlType -ne 'Allow') { continue }
    $sid = $ace.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
    if ($okSid -notcontains $sid) { Out "FAIL: $Run grants $sid"; exit 3 }
}
foreach ($e in $set) {
    $dst = Join-Path $Run $e.rel
    $null = New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst)
    [IO.File]::WriteAllBytes($dst, [IO.File]::ReadAllBytes((Join-Path $D $e.rel)))
}
foreach ($e in $set) {
    if ((Sha (Join-Path $Run $e.rel)) -ne $e.sha) { Out "FAIL: run copy sha mismatch: $($e.rel)"; exit 3 }
}
foreach ($ace in (Get-Acl -LiteralPath $Run).Access) {
    if ($ace.AccessControlType -ne 'Allow') { continue }
    if ($okSid -notcontains $ace.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value) { Out "FAIL: $Run ACL changed"; exit 3 }
}
Out "a ok: SUMS, R29, dry run and $($set.Count) pinned inputs match; Admins/SYSTEM-only run copy at $Run verified"
# (b) the dry run, ELEVATED, from the verified Admins/SYSTEM-only copy (never from the user folder)
# Non-elevated it cannot read the admin-only inputs R29 reads (S4U task list, token and trust folders),
# which is what failed at 19:43Z. Every write it makes is redirected into $Run\dryrun\sandbox by an
# exact-once substitution, and every live-writing command is mocked.
foreach ($p in @(@('dryrun_r29.ps1', $PinDry), @('FINAL_R29.ps1', $PinR29))) {
    if ((Sha (Join-Path $Run $p[0])) -ne $p[1]) { Out "FAIL: run copy $($p[0]) changed before the dry run"; exit 3 }
}
$trace = Join-Path $Run 'dryrun\trace.txt'
$con = Join-Path $Run 'dryrun_console.txt'
$t0 = Get-Date
$inner = "Set-Location -LiteralPath '$Run'; & { (whoami /groups | Select-String 'Mandatory Label') ; & '$(Join-Path $Run 'dryrun_r29.ps1')' } *> '$con'"
$enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($inner))
& powershell.exe -NoProfile -ExecutionPolicy Bypass -EncodedCommand $enc | Out-Null
$deadline = $t0.AddMinutes(15)
while (-not (Test-Path -LiteralPath $trace) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 5 }
function Show-Console { if (Test-Path -LiteralPath $con) { [IO.File]::ReadAllLines($con) | ForEach-Object { Write-Output "CON: $_" } } }
if (-not (Test-Path -LiteralPath $trace)) { Show-Console; Out 'FAIL: dry run wrote no trace within 15 min; R29 not run'; exit 4 }
Start-Sleep -Seconds 2
$lines = @([IO.File]::ReadAllLines($trace) | ForEach-Object { "DRY: $_" })
$lines | ForEach-Object { Write-Output $_ }
$okLast  = ($lines.Count -gt 0) -and ($lines[-1] -ceq $PassLine)
$okParse = [bool]($lines | Where-Object { $_ -ceq 'DRY: lint: parse errors 0' })
$okColl  = [bool]($lines | Where-Object { $_ -like 'DRY: lint: case-colliding variables 0*' })
$bad     = [bool]($lines | Where-Object { $_ -like '*unexpected forge call*' })
if (-not ($okLast -and $okParse -and $okColl -and -not $bad)) { Show-Console; Out "FAIL: dry run gate (pass=$okLast parse0=$okParse coll0=$okColl unexpected=$bad); R29 not run"; exit 5 }
if (Test-Path -LiteralPath $con) { [IO.File]::ReadAllLines($con) | Where-Object { $_ -match 'Mandatory Label' } | ForEach-Object { Write-Output "CON: $_" } }
Out 'b ok: dry run PASS, lint clean'
# (c) the real run, elevated, from the verified Admins/SYSTEM-only copy (every pinned file re-checked right before use)
foreach ($e in $set) {
    if ((Sha (Join-Path $Run $e.rel)) -ne $e.sha) { Out "FAIL: run copy changed during the dry run: $($e.rel)"; exit 3 }
}
if ((Sha (Join-Path $Run 'FINAL_R29.ps1')) -ne $PinR29) { Out 'FAIL: run copy changed before use'; exit 3 }
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Run 'FINAL_R29.ps1')
$rc = $LASTEXITCODE
Out "c: FINAL_R29 exit $rc"
$log = 'C:\ProgramData\QuantBox\final_r29.log'
if (Test-Path -LiteralPath $log) { [IO.File]::ReadAllLines($log) | Select-Object -Last 40 | ForEach-Object { Write-Output "LOG: $_" } }
exit $rc
