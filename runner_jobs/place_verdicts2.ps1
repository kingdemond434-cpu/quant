# place_verdicts2.ps1 (runner job, SYSTEM) - copy Audit's CLEARed verdict files, byte for byte, into drop_local\verdicts.
# Audit ruling 2026-12-01 23:24Z option (b): one admin job (now via QuantGuard-Runner), byte-exact copy, sha256 checked before
# and after, nothing else (no task registration, no ACL change). Runs as SYSTEM under the runner; no edits. Each write goes to verdicts\_tmp\ (a subfolder drop_pull's
# glob verdicts/* never yields as a file, same ACL by inheritance) and is then renamed into place (Audit 23:26Z note).
# Source: C:\Users\Administrator\verdict_stage2 (staged by the box session from GitHub claude/final-r25 packet_verdicts/,
# each file hash-checked). A file is copied only if its sha256 equals the pin below. A revoked
# verdict (d91a9ebfd5) is refused by name. An existing destination file with the same bytes is left
# alone; one with different bytes stops the job (never overwritten).
$ErrorActionPreference = 'Stop'
$Src = 'C:\Users\Administrator\verdict_stage2'
$Dst = 'C:\opt\bridge\quant\drop_local\verdicts'
$Pins = [ordered]@{
    'trust-bootstrap-2a0efc46e0.json'            = '14fa8e87113627a27260db72965adc9b3dac69c13ce3042331c10aef24005517'
    'gdd-bar-door-7bfffbb8bc.json'               = 'ea0c1652017c42a3c68fcb310d47d793fd81c4397c2c7eeb81d01eec8c0f6db8'
}
function Sha([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function Stop-Here([string]$m) { Write-Output "PLACE_VERDICTS STOP: $m"; exit 1 }

$id = [Security.Principal.WindowsIdentity]::GetCurrent()
if (-not (New-Object Security.Principal.WindowsPrincipal($id)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated' }
if (-not (Test-Path -LiteralPath $Dst -PathType Container)) { Stop-Here "destination missing: $Dst" }
foreach ($name in $Pins.Keys) {
    if ($name -match 'd91a9ebfd5') { Stop-Here "revoked verdict named: $name" }
    $s = Join-Path $Src $name
    if (-not (Test-Path -LiteralPath $s -PathType Leaf)) { Stop-Here "missing in stage: $name" }
    if ((Sha $s) -ne $Pins[$name]) { Stop-Here "stage sha mismatch: $name" }
    $d = Join-Path $Dst $name
    if (Test-Path -LiteralPath $d) {
        if ((Sha $d) -eq $Pins[$name]) { Write-Output "SAME $name"; continue }
        Stop-Here "destination exists with different bytes: $name"
    }
}
$Tmp = Join-Path $Dst '_tmp'
if (-not (Test-Path -LiteralPath $Tmp)) { $null = New-Item -ItemType Directory -Path $Tmp }
$n = 0
foreach ($name in $Pins.Keys) {
    $s = Join-Path $Src $name; $d = Join-Path $Dst $name
    if (Test-Path -LiteralPath $d) { continue }
    $t = Join-Path $Tmp $name
    [IO.File]::WriteAllBytes($t, [IO.File]::ReadAllBytes($s))
    if ((Sha $t) -ne $Pins[$name]) { Remove-Item -LiteralPath $t -Force; Stop-Here "tmp sha mismatch: $name" }
    Move-Item -LiteralPath $t -Destination $d
    if ((Sha $d) -ne $Pins[$name]) { Stop-Here "post-copy sha mismatch: $name" }
    Write-Output "PLACED $name $($Pins[$name])"
    $n++
}
Write-Output "PLACE_VERDICTS DONE placed=$n of $($Pins.Count)"
