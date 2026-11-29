# FINAL_R28.ps1 -- zuck's own act (run elevated). FIVE PARTS, in this fixed order. If any check
# fails it stops before every later part. Every part was cleared by the Audit thread at the exact
# sha named here.
#
# WHY. FINAL_R27 fixed the forge, and the LIVE merge 34d751ad43 is now forge PR #158 with Audit's
# CLEAR. Two faults keep it off live trading:
#   (1) its risk-suites check times out at 600 s on this box, so it can never go green;
#   (2) nothing has landed on the live branch since 2026-11-19. The seal computes cleanly (probed
#       on the box), but the commit/fetch/push after it fails, and the loop never said which step.
#   Boot r25e fixes (1) and names (2) on its first pass. It also adds the forge health check, so a
#   forge that cannot read its own live head pages on the box within five minutes, never again
#   four days later.
#
#   A. BOOT r25e at 292e87cff354c76af713b109b99e786a08f07e34 (fast-forward of r25d 923f0184),
#      staged for the box's own mover in drop_local\forge_reboot with Audit's CLEAR and the owner
#      approval file for that exact commit. This act IS the owner's approval.
#   B. FORGE HEALTH ACK. pack-396d2f0b (the pack rewritten 11-24, kept as evidence) is written
#      into FORGE_HEALTH_ACK.json beside the loop state. It stays visible in every report but does
#      not page forever. The file's ACL is set to Administrators, SYSTEM and quantgate only and
#      post-checked (Audit's note). The live-head check can never be acknowledged away.
#   C. WRITE AUDIT on the forge's pack folder (Audit's ask). The File System audit subcategory is
#      set to Success, and the pack folder gets one audit rule: any write or delete by anyone,
#      inherited. The next time a pack is rewritten, the Security log names the process and the
#      account. Nothing else is audited and no permission changes.
#   D. READ-ONLY DIAGNOSIS of the three failing tasks (MT5-AdoptRelease 0x80070002,
#      MT5-ShadowSync 0x80070003, QuantGuard-RunAs exit 1): each task's actions, principal and
#      last result, and whether every path they name exists, go into this act's log. Nothing is
#      changed. The box's adopter cannot take new code until that 0x80070002 is fixed, and only an
#      elevated read can see it.
#   E. AUDIT'S VERDICTS for the packets already in the inbox, copied byte for byte into
#      drop_local\verdicts, where the forge merges on the Auditor's CLEAR. The packets are #941
#      sign train, #1236, #249, #846 and #285. This script writes no verdict of its own and no
#      owner approval for them: #941 touches ops/box and, if the forge classes it TRUST, it
#      still waits for the owner's own word. Audit reviewed each head against LIVE of 11-18/19;
#      the forge's merge checks against today's LIVE still decide, and a conflict means a re-cut.
#
# It touches no live position, no file in the live tree and no task (D only reads). It deletes
# nothing. It takes no switches. Log: C:\ProgramData\QuantBox\final_r28.log
$ErrorActionPreference = 'Stop'
$Here  = Split-Path -Parent $MyInvocation.MyCommand.Path
$Log   = 'C:\ProgramData\QuantBox\final_r28.log'
$Forge = 'C:\ProgramData\QuantBox\forge'
$DL    = 'C:\opt\bridge\quant\drop_local'
$RB    = Join-Path $DL 'forge_reboot'
$DLV   = Join-Path $DL 'verdicts'
$OA    = 'C:\ProgramData\QuantBox\forge\owner_approvals'
$Boot  = @{ head = '292e87cff354c76af713b109b99e786a08f07e34'; name = 'boot-r25e-292e87cff'; ref = 'refs/heads/claude/boot-r25e'
            why = 'boot r25e: forge health check, risk suites get a realistic budget, a seal that does not land names its step' }
$AckPack = 'pack-396d2f0b'
$Tasks = @('MT5-AdoptRelease', 'MT5-ShadowSync', 'QuantGuard-RunAs')
$Verdicts = @('claude_pkt-sign-train-pr941-6b32a396c', 'claude_tiers-pr1236', 'claude_tiers-pr249', 'claude_tiers-pr846', 'claude_tiers-pr285')
$Pins = [ordered]@{
    'boot-r25e-292e87cff.bundle' = 'f08ff097672f979dd80d9ed146330dcab6e8b5c9240bbda1b4393f174acdfbc5'
    'verdicts\claude_boot-r25e.json' = '29fa17dc7b6681a5eec354a559b4bcdc759e2bd0ed8c78910582934299ccd81a'
    'verdicts\claude_pkt-sign-train-pr941-6b32a396c.json' = '30d9fd02486ef0b72ffcf4c9bec259a43a76797e86cb0e33a0461a1a3f76c880'
    'verdicts\claude_tiers-pr1236.json' = 'd3256123c1ca9394053db48eaa115fbd0b11eeba6a55dd609eade2cac4b2bedb'
    'verdicts\claude_tiers-pr249.json' = 'cdbc00ba8dfbe4da1f4b603b37410a220f43da21adba86906e4750b1c40c5e8f'
    'verdicts\claude_tiers-pr846.json' = '88609eb2b67060f67a2398c6ecc9322faadff76787eb2bed82e291e82f3ff1a0'
    'verdicts\claude_tiers-pr285.json' = 'f54e3db1fcd424a344a9ef0b0da37b31c1f954ec60d83586d534ae5b31f3ee3c'
}
$U8 = New-Object Text.UTF8Encoding($false)
$G  = @('-c', 'safe.directory=*', '-c', 'core.hooksPath=NUL', '-c', 'core.fsmonitor=false')
function Say([string] $m) { $l = '{0}  {1}' -f (Get-Date).ToUniversalTime().ToString('s'), $m; Add-Content -LiteralPath $Log -Value $l; $l }
function Stop-Here([string] $m) { Say "STOPPED: $m"; exit 1 }
function Get-Sha([string] $p) { return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() }
function Get-OneHead([string] $bundle) {
    $h = @(& git @G bundle list-heads $bundle 2>$null | Where-Object { $_ -match '^[0-9a-f]{40} refs/heads/' })
    if ($h.Count -ne 1) { return $null }
    return $h[0]
}
function Sid([string] $n) { return (New-Object Security.Principal.NTAccount($n)).Translate([Security.Principal.SecurityIdentifier]).Value }

# ---- 0. every input, before anything changes ----
$id = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated: run as administrator' }
foreach ($k in $Pins.Keys) {
    $p = Join-Path $Here $k
    if (-not (Test-Path -LiteralPath $p)) { Stop-Here "missing $p" }
    $x = Get-Sha $p
    if ($x -ne $Pins[$k]) { Stop-Here "$k is sha256 $x, not $($Pins[$k])" }
}
if ((Get-OneHead (Join-Path $Here "$($Boot.name).bundle")) -ne "$($Boot.head) $($Boot.ref)") { Stop-Here "the $($Boot.name) bundle's one head is not $($Boot.head)" }
foreach ($d in @($DL, $RB, $OA)) { if (-not (Test-Path -LiteralPath $d -PathType Container)) { Stop-Here "no folder $d" } }
$cfg = Get-Content -Raw -LiteralPath (Join-Path $Forge 'loop.json') | ConvertFrom-Json
$running = "$($cfg.boot)".Trim()
if ($running -notmatch '^[0-9a-f]{40}$') { Stop-Here 'cannot read the running boot from loop.json' }
$fb = "$($cfg.forge_bare)".Trim()
$packDir = Join-Path $fb 'objects\pack'
if (-not $fb -or -not (Test-Path -LiteralPath $packDir -PathType Container)) { Stop-Here "loop.json forge_bare '$fb' has no objects\pack folder" }
$stateDir = Split-Path -Parent "$($cfg.state)".Trim()
if (-not (Test-Path -LiteralPath $stateDir -PathType Container)) { Stop-Here "no loop state folder $stateDir" }
$ackIdx = @(Get-ChildItem -LiteralPath $packDir -Filter "$AckPack*.idx")
if ($ackIdx.Count -ne 1) { Stop-Here "expected exactly one $AckPack*.idx in $packDir, found $($ackIdx.Count)" }
$ackStem = [IO.Path]::GetFileNameWithoutExtension($ackIdx[0].Name)
try { $gateSid = Sid 'quantgate' } catch { Stop-Here 'the quantgate account does not exist' }
Say "inputs ok: every file matches its pinned sha256; running boot $running; forge_bare $fb; state $stateDir; ack target $ackStem"

# ---- A. boot r25e, for the box's mover ----
$tmp = Join-Path $env:TEMP ('bootchk_' + [guid]::NewGuid().ToString('N'))
& git @G clone -q --no-checkout (Join-Path $Forge 'boot-src') $tmp
& git @G -C $tmp fetch -q (Join-Path $Here "$($Boot.name).bundle") "+$($Boot.ref):refs/heads/chk" 2>$null
& git @G -C $tmp merge-base --is-ancestor $running $Boot.head
$ff = $LASTEXITCODE
Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
if ($ff -ne 0) { Stop-Here "$($Boot.head) is not a fast-forward of the running boot $running" }
$dest = Join-Path $RB "$($Boot.name).bundle"
Copy-Item -LiteralPath (Join-Path $Here "$($Boot.name).bundle") -Destination $dest -Force
$h = Get-Sha $dest
if ($h -ne $Pins["$($Boot.name).bundle"]) { Stop-Here "post-check: the staged $($Boot.name) bundle is $h" }
[IO.File]::WriteAllText((Join-Path $RB "$($Boot.name).bundle.sha256"), "$h  $($Boot.name).bundle`n", $U8)
$vd = Join-Path $RB "$($Boot.name).verdict.json"
[IO.File]::WriteAllBytes($vd, [IO.File]::ReadAllBytes((Join-Path $Here 'verdicts\claude_boot-r25e.json')))
if ((Get-Sha $vd) -ne $Pins['verdicts\claude_boot-r25e.json']) { Stop-Here "post-check: the staged $($Boot.name) verdict is not Audit's bytes" }
[IO.File]::WriteAllText((Join-Path $OA "$($Boot.head).txt"), "zuck (owner) approves $($Boot.why) ($($Boot.head))`n", $U8)
Say "A done: staged $($Boot.name) $($Boot.head) (fast-forward of $running) with Audit's CLEAR and the owner approval"

# ---- B. the forge health acknowledgement (Administrators, SYSTEM, quantgate only) ----
$ack = Join-Path $stateDir 'FORGE_HEALTH_ACK.json'
$doc = @{ packs = @($ackStem); why = "rewritten 2026-11-24 23:30Z after its 11-19 .idx; kept as evidence; its objects were restored from mirror.git by FINAL_R27 (zuck, 2026-11-28)" } | ConvertTo-Json -Compress
[IO.File]::WriteAllText($ack, $doc, $U8)
& icacls $ack /inheritance:r /grant:r '*S-1-5-32-544:(F)' '*S-1-5-18:(F)' "*$($gateSid):(M)" | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $ack failed ($LASTEXITCODE)" }
$allowed = @('S-1-5-32-544', 'S-1-5-18', $gateSid)
$wr = [int]([Security.AccessControl.FileSystemRights]::WriteData -bor [Security.AccessControl.FileSystemRights]::AppendData -bor [Security.AccessControl.FileSystemRights]::Delete -bor [Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership)
foreach ($r in (Get-Acl -LiteralPath $ack).Access) {
    if ("$($r.AccessControlType)" -ne 'Allow') { continue }
    $s = $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
    if ((([int]$r.FileSystemRights) -band $wr) -and ($allowed -notcontains $s)) { Stop-Here "post-check: $s can still write $ack" }
}
if (((Get-Content -Raw -LiteralPath $ack | ConvertFrom-Json).packs) -notcontains $ackStem) { Stop-Here "post-check: $ack does not name $ackStem" }
Say "B done: $ack names $ackStem; only Administrators, SYSTEM and quantgate can write it (post-checked)"

# ---- C. write audit on the forge pack folder ----
& auditpol /set '/subcategory:{0CCE921D-69AE-11D9-BED3-505054503030}' /success:enable | Out-Null
if ($LASTEXITCODE) { Stop-Here "auditpol File System success failed ($LASTEXITCODE)" }
$di = Get-Item -LiteralPath $packDir
$sd = $di.GetAccessControl([Security.AccessControl.AccessControlSections]::Audit)
$rights = [Security.AccessControl.FileSystemRights]'WriteData, AppendData, WriteExtendedAttributes, WriteAttributes, Delete, DeleteSubdirectoriesAndFiles, ChangePermissions, TakeOwnership'
$rule = New-Object Security.AccessControl.FileSystemAuditRule((New-Object Security.Principal.SecurityIdentifier('S-1-1-0')), $rights,
        [Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit', [Security.AccessControl.PropagationFlags]::None,
        [Security.AccessControl.AuditFlags]::Success)
$sd.AddAuditRule($rule)
$di.SetAccessControl($sd)
$got = @($di.GetAccessControl([Security.AccessControl.AccessControlSections]::Audit).GetAuditRules($true, $true, [Security.Principal.SecurityIdentifier]) |
         Where-Object { $_.IdentityReference.Value -eq 'S-1-1-0' -and (([int]$_.FileSystemRights) -band [int][Security.AccessControl.FileSystemRights]::WriteData) })
if ($got.Count -lt 1) { Stop-Here "post-check: no write-audit rule on $packDir" }
Say "C done: File System success auditing on; $packDir audits every write and delete by anyone (event 4663 names the process and account)"

# ---- D. read-only diagnosis of the failing tasks ----
foreach ($tn in $Tasks) {
    $t = @(Get-ScheduledTask -TaskName $tn -ErrorAction SilentlyContinue)
    if ($t.Count -eq 0) { Say "D $tn : no such task"; continue }
    foreach ($task in $t) {
        $inf = $task | Get-ScheduledTaskInfo
        Say ("D {0}{1} : state {2}; last run {3:s}; last result 0x{4:X8}; principal {5} logon {6} runlevel {7}" -f $task.TaskPath, $task.TaskName, $task.State, $inf.LastRunTime, $inf.LastTaskResult, $task.Principal.UserId, $task.Principal.LogonType, $task.Principal.RunLevel)
        foreach ($a in @($task.Actions)) {
            Say "D   action Execute=[$($a.Execute)] Arguments=[$($a.Arguments)] WorkingDirectory=[$($a.WorkingDirectory)]"
            $exe = [Environment]::ExpandEnvironmentVariables("$($a.Execute)".Trim('"'))
            $found = if ([IO.Path]::IsPathRooted($exe)) { Test-Path -LiteralPath $exe } else { [bool](Get-Command $exe -ErrorAction SilentlyContinue) }
            Say "D     Execute exists: $found ($exe)"
            if ("$($a.WorkingDirectory)") { $wd = [Environment]::ExpandEnvironmentVariables("$($a.WorkingDirectory)".Trim('"')); Say "D     WorkingDirectory exists: $(Test-Path -LiteralPath $wd -PathType Container) ($wd)" }
            foreach ($m in [regex]::Matches("$($a.Arguments)", '(?i)[a-z]:\\[^"''\s]+|"[a-z]:\\[^"]+"')) {
                $pth = [Environment]::ExpandEnvironmentVariables($m.Value.Trim('"'))
                Say "D     argument path exists: $(Test-Path -LiteralPath $pth) ($pth)"
            }
        }
    }
}
Say 'D done: task diagnosis written above (nothing changed)'

# ---- E. Audit's verdicts for the packets already in the inbox ----
if (-not (Test-Path -LiteralPath $DLV)) { $null = New-Item -ItemType Directory -Force -Path $DLV }
foreach ($v in $Verdicts) {
    $dst = Join-Path $DLV "$v.json"
    [IO.File]::WriteAllBytes($dst, [IO.File]::ReadAllBytes((Join-Path $Here "verdicts\$v.json")))
    if ((Get-Sha $dst) -ne $Pins["verdicts\$v.json"]) { Stop-Here "post-check: $dst is not Audit's bytes" }
}
Say "E done: Audit's verdicts for $($Verdicts.Count) packet(s) staged in $DLV (post-checked)"

Say 'DONE: r25e is staged, the forge health check has its acknowledgement, pack writes are audited, the task faults are named in this log and the verdicts are staged; the box takes them on its next pass'
'ALL DONE - nothing more is needed from you'
