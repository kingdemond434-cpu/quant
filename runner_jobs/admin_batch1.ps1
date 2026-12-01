# admin_batch1.ps1 -- one admin job (Audit rulings 12-01 20:27Z and 20:29Z), run ELEVATED, in this order:
#   1. disable the accidental QuantGuard-GuardRefresh (registered by the 19:59Z elevated dry run, pointing at the
#      r29_run sandbox); read back State = Disabled. Not deleted. Must precede 2 (2 lets #166/#158 merge).
#   2. restore forge\box-tokens' ACL exactly from FINAL_R29 step 6's backup (box-tokens-20261201T195954Z.acl),
#      with icacls /restore against the PARENT folder (icacls /save /T records names relative to the folder);
#      read back quantgate RX on each token file; write a RESTORE row to rules_log; then wait (max 12 min) for a
#      QuantForge-Loop pass written after the restore whose LOOP_LAST holds no PermissionError.
#   inbox\verdicts is left as it is (Audit: step 6 v2 retired pending the loop's own account).
# Touches no position, no money path, no trust folder. Prints no token. Log: C:\ProgramData\QuantBox\admin_batch1.log
$ErrorActionPreference = 'Stop'
$Root  = 'C:\ProgramData\QuantBox'
$Forge = Join-Path $Root 'forge'
$Log   = Join-Path $Root 'admin_batch1.log'
$Task  = 'QuantGuard-GuardRefresh'
$Ruling = 'Audit 12-01 20:29Z: restore box-tokens ACL from the 19:59:54Z backup (FINAL_R29 step 6 cut QuantForge-Loop, which runs as quantgate, off its tokens)'
function Say([string] $m) { $l = '{0}  {1}' -f (Get-Date).ToUniversalTime().ToString('s'), $m; Add-Content -LiteralPath $Log -Value $l; $l }
function Stop-Here([string] $m) { Say "STOPPED: $m"; exit 1 }
$id = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated: run as administrator' }

# ---- 1. disable the accidental guard refresh ----
$t = Get-ScheduledTask -TaskName $Task -ErrorAction SilentlyContinue
if (-not $t) {
    Say "1: $Task is not registered; nothing to disable"
} else {
    $acts = (@($t.Actions) | ForEach-Object { "$($_.Execute) $($_.Arguments)" }) -join ' ; '
    Say "1: $Task found, state $($t.State), principal $($t.Principal.UserId), action: $acts"
    if ("$($t.State)" -ne 'Disabled') { $null = Disable-ScheduledTask -TaskName $Task }
    $s = "$((Get-ScheduledTask -TaskName $Task).State)"
    if ($s -ne 'Disabled') { Stop-Here "1: $Task state is $s after Disable-ScheduledTask" }
    Say "1 done: $Task read back Disabled (not deleted)"
}

# ---- 2. restore the token folder ACL from step 6's backup ----
$cfg = Get-Content -Raw -LiteralPath (Join-Path $Forge 'loop.json') | ConvertFrom-Json
$Tok = "$($cfg.tokens)".Trim()
if (-not $Tok -or -not (Test-Path -LiteralPath $Tok)) { Stop-Here "2: token folder '$Tok' not found" }
$bak = Join-Path $Root 'acl_backup\box-tokens-20261201T195954Z.acl'
if (-not (Test-Path -LiteralPath $bak) -or (Get-Item -LiteralPath $bak).Length -eq 0) { Stop-Here "2: backup $bak missing or empty" }
$parent = Split-Path -Parent $Tok
$t0 = Get-Date
& icacls $parent /restore $bak /C | Out-Null
if ($LASTEXITCODE) { Stop-Here "2: icacls /restore $bak on $parent failed ($LASTEXITCODE)" }
$qg = (New-Object Security.Principal.NTAccount('quantgate')).Translate([Security.Principal.SecurityIdentifier]).Value
$rx = [int]([Security.AccessControl.FileSystemRights]::ReadAndExecute)
$files = @(Get-ChildItem -LiteralPath $Tok -File -Force)
$missing = @()
foreach ($f in $files) {
    $ok = $false
    foreach ($r in (Get-Acl -LiteralPath $f.FullName).Access) {
        if ("$($r.AccessControlType)" -ne 'Allow') { continue }
        if ($r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -ne $qg) { continue }
        if ((([int]$r.FileSystemRights) -band $rx) -eq $rx) { $ok = $true }
    }
    if (-not $ok) { $missing += $f.Name }
}
Say "2: restored; quantgate RX on $($files.Count - $missing.Count) of $($files.Count) token file(s)$(if ($missing.Count) { '; without: ' + ($missing -join ', ') })"
$rulesLog = "$($cfg.rules_log)".Trim()
if ($rulesLog) {
    $row = @{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; class = 'RESTORE'; change = 'box-tokens ACL restored from FINAL_R29 step 6 backup'
              target = $Tok; backup = $bak; by = 'admin_batch1 (zuck delegation 12-01 19:43:18Z)'; audit = $Ruling } | ConvertTo-Json -Compress
    Add-Content -LiteralPath $rulesLog -Value $row -Encoding UTF8
    Say '2: RESTORE row written to the rules-change log'
}
if ($missing.Count) { Stop-Here "2 post-check: quantgate still lacks RX on $($missing -join ', ')" }

# ---- 2b. one loop pass after the restore, clean ----
$LL = Join-Path $Forge 'LOOP_LAST.json'
$deadline = $t0.AddMinutes(12)
$clean = $false
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 20
    if (-not (Test-Path -LiteralPath $LL)) { continue }
    if ((Get-Item -LiteralPath $LL).LastWriteTime -le $t0) { continue }
    $txt = [IO.File]::ReadAllText($LL)
    if ($txt -match 'PermissionError|Errno 13') { Stop-Here '2b: the first loop pass after the restore still reports PermissionError' }
    $clean = $true; break
}
if (-not $clean) { Stop-Here '2b: no QuantForge-Loop pass wrote LOOP_LAST within 12 min of the restore' }
Say "2b done: a loop pass at $((Get-Item -LiteralPath $LL).LastWriteTime.ToUniversalTime().ToString('s'))Z ran with no PermissionError"
Say 'DONE: accidental guard refresh disabled; token access restored; the loop reads its tokens again'
exit 0
