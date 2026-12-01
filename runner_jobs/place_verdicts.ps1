# place_verdicts.ps1 - copy Audit's CLEARed verdict files, byte for byte, into drop_local\verdicts.
# Audit ruling 2026-12-01 23:24Z option (b): one admin job, byte-exact copy, sha256 checked before
# and after, nothing else (no task registration, no ACL change). Run elevated, no edits.
# Source: C:\Users\Administrator\verdict_stage (staged from GitHub claude/final-r25 packet_verdicts/,
# each file hash-checked). A file is copied only if its sha256 equals the pin below. A revoked
# verdict (d91a9ebfd5) is refused by name. An existing destination file with the same bytes is left
# alone; one with different bytes stops the job (never overwritten).
$ErrorActionPreference = 'Stop'
$Src = 'C:\Users\Administrator\verdict_stage'
$Dst = 'C:\opt\bridge\quant\drop_local\verdicts'
$Pins = [ordered]@{
    'trust-bootstrap-4a5ca38f63.json'            = '630a836cbc2b82b21eaf9c35543a67a81f6aca50dbcc1f374bf5024ea272a3bd'
    'ftmo-own-worlds-4fbaec6e40.json'            = 'b99a9209f01c64417d8974eb23a4ac6dab1fdddda9b0d7e29efdf243492fbccd'
    'fill-join-v2-05c7d8693a.json'               = '445cf186e7248cdb1b877df112b138bf8a703d8c94ce93ff84e0f42bed015f93'
    'fill-join-followup-7f644ea3a8.json'         = 'c50f62eea6d4bf38ab21469dc79d066c93a88492471c111a6593862d1df1e854'
    'fill-join-debt-22dee0b4e8.json'             = '0052535ffe53fcba355da36f36105771b7535791a832279a67e7c5e7ee01e0f8'
    'scalp-bars-never-shorten-acf61a2780.json'   = 'c04e618f31e35ac324170396a9e8d804f2864a2c2c7828d8ccbfa4443861194c'
    'scoreboard-9bf3ed4c92.json'                 = '3ba663f3f780fd769207f9a3aee924c2778ff26c4697e5a688491a221d78489a'
    'pkt-research-r5-prewarm-5ba33e740e.json'    = 'e675540b4c6f72597900da9c067519d9ce752b6fae407a2a3b2f48cab72b14dc'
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
$n = 0
foreach ($name in $Pins.Keys) {
    $s = Join-Path $Src $name; $d = Join-Path $Dst $name
    if (Test-Path -LiteralPath $d) { continue }
    [IO.File]::WriteAllBytes($d, [IO.File]::ReadAllBytes($s))
    if ((Sha $d) -ne $Pins[$name]) { Stop-Here "post-copy sha mismatch: $name" }
    Write-Output "PLACED $name $($Pins[$name])"
    $n++
}
Write-Output "PLACE_VERDICTS DONE placed=$n of $($Pins.Count)"
