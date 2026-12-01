# FINAL_R29.ps1 -- zuck's own act (run elevated). ONE PASTE that runs FINAL_R28 inside it.
# Each part was cleared by the Audit thread at the exact sha named here. If any check fails, the
# script stops before every later part.
#
# WHY. Nothing has merged on the box forge since 2026-11-20. The trust pin (11-20) was measured at
# bootstrap head 8e551ed3, but LIVE (a301e334) never received ops/box_git. The pinned checker
# cannot measure LIVE, so every PR reads TRUST/unmeasured, including the live merge #158
# (34d751ad43). The pin writer then skips it before it even reads an owner line. The exit is
# already in the checker:
#   - land the bootstrap head itself (forge PR claude/box-git-bootstrap; its class is BOOTSTRAP);
#   - LIVE's trust set then equals the pin;
#   - #158 becomes a measurable TRUST change, which the owner's AUTHORIZE TRUST covers.
#
# PARTS, IN AUDIT'S ORDER (12-01 16:29-16:53Z):
#   0. INPUTS. Every file matches its pinned sha256. The pin still reads t_hash eee923e2... and
#      bootstrap_head 8e551ed3. Forge PR #158's head is 34d751ad43 and it has fewer than 50
#      comments. If any of this differs, the script stops.
#   1. THE SWITCH. desks\mt5\data\PROBE_TIER_OFF is created with its marker line. A switch that is
#      already there is left as it is. The probe tier in 34d751ad43 must not trade before its
#      gates (one-door slim) are live.
#   1b. THE PIN WRITER TASK, before the owner line. QuantForge-Pin is registered exactly as the
#      installer does it (SYSTEM, every 5 minutes, trust-folder code, the fixed Python314
#      python.exe), and only if it is absent. (The cloud read could not see it; zuck's box run found it
#      present, in which case this step leaves it as it is.) Without it no owner
#      authorization would ever be recorded and the pin would never follow LIVE. Step 0 stops
#      unless trust\pin_writer.py is byte-identical to the 8e551ed3 blob the pin was measured
#      with.
#   2. THE TRUST ACT. quant-admin posts on #158 exactly:
#        AUTHORIZE TRUST 34d751ad438ae5659ee8a5cad57e04faf98e595d
#      It authenticates with a temporary password held in memory only, the installer's own
#      pattern, and scrambles that password at the end. It is used once: nothing is posted if
#      the line is already there. The line takes effect only once LIVE carries the trust set
#      (the bootstrap PR has merged); until then the pin writer does not read it. The authority
#      is zuck's own words, 2026-11-27 23:25:45Z, which go into the rules-change log.
#   3. FINAL_R28, unchanged (sha256 1b67be89...), run from its own folder: boot r25e, forge
#      health ack, pack write audit, task diagnosis, its five verdicts. Skipped if its log
#      already says DONE.
#   4. AUDIT'S VERDICTS, byte for byte, into drop_local\verdicts. Each names its packet's branch,
#      and the bootstrap verdict is first. A verdict whose PR does not exist yet waits there.
#   5. THE SWITCH CHECK. probe_switch_check.ps1 is installed in a folder only Administrators and
#      SYSTEM can write (post-checked). It runs as task QuantGuard-ProbeSwitch (SYSTEM, every 5
#      minutes, python -I, a 10-minute evaluator limit; Audit MF2 ruling (a)) and is started once
#      now. Its state and log go to probe_switch_data. A scrubbed PROBE_SWITCH.json goes to
#      C:\ProgramData\QuantBox\state-outbox\probe_switch. NOTE: nothing ships state-outbox off
#      the box yet (the box status push is a separate item), so until it does the coordinator
#      cannot see the switch state from the cloud.
#   6. THE GRANTS (Audit 12-01 18:37Z). quantgate's grants on the forge tokens and on
#      QuantBox\inbox\verdicts are removed, after an icacls /save backup into QuantBox\acl_backup
#      (Admins/SYSTEM only). Post-check: nobody outside Administrators, SYSTEM and Administrator can
#      read a token or write the verdict inbox. Logged here and in the rules-change log.
#   7. THE GUARD REFRESH, armed now, acting later. guard_refresh_34d.ps1 goes into an Admins/SYSTEM-only
#      folder and runs as QuantGuard-GuardRefresh (SYSTEM, every 5 minutes). It waits until the forge's
#      LIVE contains 34d751ad43, then checks the pinned adopt guard tree out at 34d (One pipe's C4 step),
#      post-checks it, rolls back to 4d61929c7 on any failure, and goes quiet after DONE or FAILED.
#   8. READ-ONLY: WHY MT5-AdoptRelease EXITS 2. Since 11-27 the adopter has exited 2 every run before
#      writing its log (task result 0x80070002 = exit 2). Its -Pinned pre-checks print to stdout only,
#      so this step re-runs exactly those reads (python.txt, the pinned interpreter, the fence probe)
#      and writes the answer into this log. It changes nothing and never stops the script.
#
# It touches no live position. It deletes nothing except its own temporary files, and changes no
# money-path task. Log: C:\ProgramData\QuantBox\final_r29.log
$ErrorActionPreference = 'Stop'
$Here   = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root   = 'C:\ProgramData\QuantBox'
$Log    = Join-Path $Root 'final_r29.log'
$Forge  = Join-Path $Root 'forge'
$Bin    = Join-Path $Forge 'gitea.exe'
$Ini    = Join-Path $Forge 'custom\conf\app.ini'
$PinF   = Join-Path $Root 'trust\pin.json'
$DLV    = 'C:\opt\bridge\quant\drop_local\verdicts'
$Switch = 'C:\opt\quant\desks\mt5\data\PROBE_TIER_OFF'
$Marker = 'PROBE_TIER_OFF by the R29 probe switch check (Audit CLEAR 2026-12-01): the probe tier stays off until the one-door gates are byte-verified live.'
$PSDir  = Join-Path $Root 'probe_switch'
$PR     = 158
$Head   = '34d751ad438ae5659ee8a5cad57e04faf98e595d'
$Line   = "AUTHORIZE TRUST $Head"
$Quote  = 'zuck 2026-11-27 23:25:45Z: "Yes, land One pipe''s LIVE merge 34d751ad43 with the gate, manifest and trust-set changes."'
$PinT   = 'eee923e26757b0602c550fed7928d4c041318d83b28991598956de74d3994065'
$PinB   = '8e551ed3b049f6a3e9fca01640de05134daf75bd'
$PwSha  = '9ab6dbdb8b481cd9bf669551f002c36fe8c177b3461babc8cb667a76bff46778'
$PyExe  = 'C:\Program Files\Python314\python.exe'
$Outbox = 'C:\ProgramData\QuantBox\state-outbox'
$R28Log = Join-Path $Root 'final_r28.log'
$Verdicts = @('trust-bootstrap-8e551ed3b0', 'pkt-one-door-slim-ceb0852b30', 'pkt-gdd-source-discovery-a1a1a76c34',
              'pkt-gdd-swarm-producer-29db7fd0e7', 'pkt-gdd-zero-spread-quality-5ca308dbde', 'pkt-gdd-tick-spread-39d66b242c',
              'pkt-gdd-tick-spread-r2-2b66e23fd1', 'pkt-relay-terms-rulings-bc24ec1e43', 'account-trades-7638daa650',
              'e8-venue-reason-4cd8833bdc')
$Pins = [ordered]@{
    'probe_switch_check.ps1' = 'd184c5d147c4883840319767d12a14032f2fd368c0907183eb217fddef72bd14'
    'guard_refresh_34d.ps1' = 'd131cd3360dcc99ad6edf0733bab00aeffe5a1594d30846f63884a5785a7f786'
    'verdicts\account-trades-7638daa650.json' = '7fb246ae6a08b0b214e168198b0c04a33ad9d15f87fa9727e018952db615aabb'
    'verdicts\e8-venue-reason-4cd8833bdc.json' = 'ef9d3f22cd4979d8a562533f3ccf3b1a88dfe0425379c35e16782992945b1779'
    'verdicts\pkt-gdd-source-discovery-a1a1a76c34.json' = '0da3573ce96b325190689d399f746840ca15d75dd69e590d5e922bef8e7d514e'
    'verdicts\pkt-gdd-swarm-producer-29db7fd0e7.json' = '93e6da422fb3f744510215ffb2d1f577fa667aa82b4bde6e6fbb7ea81a2fad7a'
    'verdicts\pkt-gdd-tick-spread-39d66b242c.json' = '5363702be05ca99924823f06667ca1bcb486e8c526e39d45727d7a329524fed8'
    'verdicts\pkt-gdd-tick-spread-r2-2b66e23fd1.json' = '9b0ec94b120e6db2cdae0f3448e5fa452949b1ed4bac10f707a2635e65222812'
    'verdicts\pkt-gdd-zero-spread-quality-5ca308dbde.json' = '6cf26f5c0c1b20bfad0a9388056d8ffe1c6c0841371aa0764f7377a3eb275ede'
    'verdicts\pkt-one-door-slim-ceb0852b30.json' = '1d265fafe051c48544993051580e82ae33782ddb51b225478fdbbdcaf58c2f57'
    'verdicts\pkt-relay-terms-rulings-bc24ec1e43.json' = '934ee90b1802e6144e51e89b34dd3d8caa137b4281a33a5af98f1dcc950286b2'
    'verdicts\trust-bootstrap-8e551ed3b0.json' = 'c1d20ce00bf6754dacf374da6029020169880a3059462bf4820dd9abf3077bff'
    'final_r28\FINAL_R28.ps1' = '1b67be8956268da78a7df2108cb97eb6e8d08fb0472069d2e2d61de780674b9c'
    'final_r28\boot-r25e-292e87cff.bundle' = 'f08ff097672f979dd80d9ed146330dcab6e8b5c9240bbda1b4393f174acdfbc5'
    'final_r28\verdicts\claude_boot-r25e.json' = '29fa17dc7b6681a5eec354a559b4bcdc759e2bd0ed8c78910582934299ccd81a'
    'final_r28\verdicts\claude_pkt-sign-train-pr941-6b32a396c.json' = '30d9fd02486ef0b72ffcf4c9bec259a43a76797e86cb0e33a0461a1a3f76c880'
    'final_r28\verdicts\claude_tiers-pr1236.json' = 'd3256123c1ca9394053db48eaa115fbd0b11eeba6a55dd609eade2cac4b2bedb'
    'final_r28\verdicts\claude_tiers-pr249.json' = 'cdbc00ba8dfbe4da1f4b603b37410a220f43da21adba86906e4750b1c40c5e8f'
    'final_r28\verdicts\claude_tiers-pr285.json' = 'f54e3db1fcd424a344a9ef0b0da37b31c1f954ec60d83586d534ae5b31f3ee3c'
    'final_r28\verdicts\claude_tiers-pr846.json' = '88609eb2b67060f67a2398c6ecc9322faadff76787eb2bed82e291e82f3ff1a0'
}
$U8 = New-Object Text.UTF8Encoding($false)
function Say([string] $m) { $l = '{0}  {1}' -f (Get-Date).ToUniversalTime().ToString('s'), $m; Add-Content -LiteralPath $Log -Value $l; $l }
function Stop-Here([string] $m) { Say "STOPPED: $m"; exit 1 }
function Get-Sha([string] $p) { return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() }
function New-Secret([int] $bytes = 24) {
    $b = New-Object byte[] $bytes
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
    return ([Convert]::ToBase64String($b) -replace '[+/=]', 'x')
}
function Forge([string[]] $a) {
    $ErrorActionPreference = 'Continue'
    $all = @(& $Bin --config $Ini --work-path $Forge @a 2>&1)
    $rc = $LASTEXITCODE
    $so = ($all | Where-Object { $_ -isnot [Management.Automation.ErrorRecord] } | Out-String).Trim()
    return @{ rc = $rc; out = $so }
}

# ---- 0. every input, before anything changes ----
$id = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $id.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated: run as administrator' }
foreach ($k in $Pins.Keys) {
    $p = Join-Path $Here $k
    if (-not (Test-Path -LiteralPath $p)) { Stop-Here "missing $p" }
    $x = Get-Sha $p
    if ($x -ne $Pins[$k]) { Stop-Here "$k is sha256 $x, not $($Pins[$k])" }
}
$PwF = Join-Path $Root 'trust\pin_writer.py'
if (-not (Test-Path -LiteralPath $PwF)) { Stop-Here "missing $PwF" }
if ((Get-Sha $PwF) -ne $PwSha) { Stop-Here "$PwF is not the pinned pin writer ($PwSha)" }
if (-not (Test-Path -LiteralPath $PyExe)) { Stop-Here "missing $PyExe" }
foreach ($f in @($Bin, $Ini, $PinF)) { if (-not (Test-Path -LiteralPath $f)) { Stop-Here "missing $f" } }
$pin = Get-Content -Raw -LiteralPath $PinF | ConvertFrom-Json
if ("$($pin.t_hash)" -ne $PinT) { Stop-Here "the pin's t_hash is $($pin.t_hash), not $PinT" }
if ("$($pin.bootstrap_head)" -ne $PinB) { Stop-Here "the pin's bootstrap_head is $($pin.bootstrap_head), not $PinB" }
$cfg = Get-Content -Raw -LiteralPath (Join-Path $Forge 'loop.json') | ConvertFrom-Json
$api = "$("$($cfg.forge_url)".TrimEnd('/'))/api/v1"
$rulesLog = "$($cfg.rules_log)".Trim()
$cert = "$($cfg.ca)".Trim()
if (-not (Test-Path -LiteralPath $cert)) { Stop-Here "no forge certificate $cert" }
$thumb = (New-Object Security.Cryptography.X509Certificates.X509Certificate2 $cert).Thumbprint
# A compiled callback: in Windows PowerShell 5.1 a scriptblock callback runs on a thread with no
# runspace and every forge request fails ("There is no Runspace available"; box run 12-01 17:4xZ).
# Same pin: the forge's own certificate thumbprint, nothing else.
if (-not ('R29PinCb' -as [type])) {
    Add-Type -TypeDefinition @"
using System.Net.Security; using System.Security.Cryptography.X509Certificates;
public static class R29PinCb {
    public static string T;
    public static bool Ok(object s, X509Certificate c, X509Chain ch, SslPolicyErrors e) { return c != null && T != null && c.GetCertHashString() == T; }
}
"@
}
[R29PinCb]::T = $thumb
$cb = [Delegate]::CreateDelegate([Net.Security.RemoteCertificateValidationCallback], [R29PinCb], 'Ok'); [Net.ServicePointManager]::ServerCertificateValidationCallback = $cb
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
# a read-only look at #158 with the box's read-only adopt account (the token is never printed)
$ro = @{ Authorization = 'token ' + (Get-Content -Raw -LiteralPath (Join-Path "$($cfg.tokens)" 'adopt.token')).Trim() }
# (PowerShell variable names ignore case: a response named like the PR-number variable overwrote 158 in the 19:09Z run.)
$prInfo = Invoke-RestMethod -UseBasicParsing -Method GET -Uri "$api/repos/quant/quant/pulls/$PR" -Headers $ro
if ("$($prInfo.head.sha)" -ne $Head) { Stop-Here "forge PR #$PR head is $($prInfo.head.sha), not $Head" }
if ("$($prInfo.state)" -ne 'open') { Stop-Here "forge PR #$PR is $($prInfo.state)" }
if ("$PR" -ne '158') { Stop-Here "internal: `$PR is '$PR', not 158" }
$ncom = [int]$prInfo.comments
$ro = $null
Say "inputs ok: every file matches its pinned sha256; pin t_hash $($PinT.Substring(0,12)) bootstrap $($PinB.Substring(0,12)); #$PR open at $($Head.Substring(0,12)) with $ncom comment(s)"

# ---- 1. the switch ----
if (Test-Path -LiteralPath $Switch) {
    Say "1 done: $Switch already exists (left as it is)"
} else {
    [IO.File]::WriteAllText($Switch, "$Marker`n", $U8)
    if (([IO.File]::ReadAllText($Switch)).Trim() -ne $Marker) { Stop-Here "post-check: $Switch does not carry the marker" }
    Say "1 done: created $Switch with its marker line"
}

# ---- 1b. the pin writer's own task, BEFORE the owner line (the installer's step, missing here) ----
# Without QuantForge-Pin nothing ever records an owner authorization or moves the pin when LIVE
# moves, so the forge would wedge again on the first merge after #158. Registered exactly as
# install_box_forge.ps1 does: SYSTEM, every 5 minutes, code from the trust folder only.
$trustDir = Join-Path $Root 'trust'
$pw = Join-Path $trustDir 'pin_writer.py'
$py = $PyExe
$cfgPath = Join-Path $Forge 'loop.json'
if (-not (Test-Path -LiteralPath $pw)) { Stop-Here "no pin writer at $pw" }
if (Get-ScheduledTask -TaskName 'QuantForge-Pin' -ErrorAction SilentlyContinue) {
    Say '1b done: QuantForge-Pin already exists (left as it is)'
} else {
    $pAct = New-ScheduledTaskAction -Execute $py -Argument "-I `"$pw`" --config `"$cfgPath`""
    $pTrg = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) -RepetitionInterval (New-TimeSpan -Minutes 5)
    $pSet = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 3) -StartWhenAvailable
    Register-ScheduledTask -TaskName 'QuantForge-Pin' -Action $pAct -Trigger $pTrg -Settings $pSet -User 'SYSTEM' -RunLevel Highest -Force | Out-Null
    Say "1b done: QuantForge-Pin every 5 minutes as SYSTEM (pin_writer.py sha256 $(Get-Sha $pw))"
}

# ---- 2. the trust act (zuck's own, single use) ----
$adminPass = New-Secret 24
$r = Forge @('admin', 'user', 'change-password', '--username', 'quant-admin', '--password', $adminPass, '--must-change-password=false')
if ($r.rc -ne 0) { $adminPass = $null; Stop-Here "could not take quant-admin for this run (rc $($r.rc))" }
$hdr = @{ Authorization = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("quant-admin:$adminPass")) }
$adminPass = $null
$posted = $false
try {
    $all = @(); $page = 1
    do {
        $got = @(Invoke-RestMethod -UseBasicParsing -Method GET -Uri "$api/repos/quant/quant/issues/$PR/comments?page=$page&limit=50" -Headers $hdr)
        $all += $got; $page++
    } while ($got.Count -eq 50 -and $page -le 40)
    $mine = @($all | Where-Object { "$($_.body)".Trim() -eq $Line -and "$($_.user.login)" -eq 'quant-admin' })
    if ($mine.Count -gt 0) {
        Say "2 done: the line is already on #$PR (comment $($mine[0].id)); not posted again (single use)"
    } else {
        if ($all.Count -ge 50) { throw "#$PR has $($all.Count) comments: the pin writer reads only the first 50, so the line would never be read" }
        $c = Invoke-RestMethod -UseBasicParsing -Method POST -Uri "$api/repos/quant/quant/issues/$PR/comments" -Headers $hdr `
             -ContentType 'application/json' -Body (@{ body = $Line } | ConvertTo-Json -Compress)
        if ("$($c.body)".Trim() -ne $Line -or "$($c.user.login)" -ne 'quant-admin') { throw 'post-check: the posted comment is not the exact owner line' }
        $posted = $true
        Say "2 done: quant-admin posted '$Line' on #$PR (comment $($c.id))"
    }
} catch {
    $why = "$($_.Exception.Message)"
    $null = Forge @('admin', 'user', 'change-password', '--username', 'quant-admin', '--password', (New-Secret 32), '--must-change-password=false')
    $hdr = $null
    Stop-Here "trust act: $why (quant-admin scrambled)"
}
$s = Forge @('admin', 'user', 'change-password', '--username', 'quant-admin', '--password', (New-Secret 32), '--must-change-password=false')
$hdr = $null
if ($s.rc -ne 0) { Stop-Here 'could not scramble quant-admin: run this script again before anything else' }
if ($rulesLog) {
    $row = @{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; class = 'OWNER_AUTHORIZE_TRUST'; pr = $PR; head = $Head
              line = $Line; posted = $posted; by = 'FINAL_R29, run elevated by zuck'; authority = $Quote
              audit = 'Audit CLEAR 12-01 16:43Z/16:50Z (autonomy/CONSTITUTION_AUDIT_RULING.md)' } | ConvertTo-Json -Compress
    Add-Content -LiteralPath $rulesLog -Value $row -Encoding UTF8
}
Say "2 closed: quant-admin scrambled (no stored or known credential); rules-change log row written"

# ---- 3. FINAL_R28, unchanged ----
$r28done = (Test-Path -LiteralPath $R28Log) -and [bool](Select-String -LiteralPath $R28Log -SimpleMatch -Pattern 'DONE: r25e is staged' -Quiet)
if ($r28done) {
    Say '3 done: FINAL_R28 already completed earlier (its log says DONE); not run again'
} else {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Here 'final_r28\FINAL_R28.ps1')
    if ($LASTEXITCODE -ne 0) { Stop-Here "FINAL_R28 stopped (exit $LASTEXITCODE): read $R28Log" }
    Say '3 done: FINAL_R28 ran to DONE'
}

# ---- 4. Audit's verdicts, byte for byte ----
if (-not (Test-Path -LiteralPath $DLV)) { $null = New-Item -ItemType Directory -Force -Path $DLV }
foreach ($v in $Verdicts) {
    $dst = Join-Path $DLV "$v.json"
    [IO.File]::WriteAllBytes($dst, [IO.File]::ReadAllBytes((Join-Path $Here "verdicts\$v.json")))
    if ((Get-Sha $dst) -ne $Pins["verdicts\$v.json"]) { Stop-Here "post-check: $dst is not Audit's bytes" }
}
Say "4 done: $($Verdicts.Count) Audit verdict(s) staged in $DLV (post-checked); the bootstrap verdict is among them"

# ---- 5. the standing switch check (SYSTEM; script in an Admins/SYSTEM-only folder) ----
$null = New-Item -ItemType Directory -Force -Path $PSDir
& icacls $PSDir /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $PSDir failed ($LASTEXITCODE)" }
$data = Join-Path $Root 'probe_switch_data'
$null = New-Item -ItemType Directory -Force -Path $data
& icacls $data /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $data failed ($LASTEXITCODE)" }
$null = New-Item -ItemType Directory -Force -Path (Join-Path $Outbox 'probe_switch')
$chk = Join-Path $PSDir 'probe_switch_check.ps1'
[IO.File]::WriteAllBytes($chk, [IO.File]::ReadAllBytes((Join-Path $Here 'probe_switch_check.ps1')))
if ((Get-Sha $chk) -ne $Pins['probe_switch_check.ps1']) { Stop-Here "post-check: $chk is not the cleared bytes" }
$wr = [int]([Security.AccessControl.FileSystemRights]::WriteData -bor [Security.AccessControl.FileSystemRights]::AppendData -bor [Security.AccessControl.FileSystemRights]::Delete -bor [Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership)
foreach ($t in @($PSDir, $chk)) {
    foreach ($r in (Get-Acl -LiteralPath $t).Access) {
        if ("$($r.AccessControlType)" -ne 'Allow') { continue }
        $sid = $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
        if ((([int]$r.FileSystemRights) -band $wr) -and (@('S-1-5-32-544', 'S-1-5-18') -notcontains $sid)) { Stop-Here "post-check: $sid can write $t" }
    }
}
$act = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$chk`""
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$set = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 20) -StartWhenAvailable
Register-ScheduledTask -TaskName 'QuantGuard-ProbeSwitch' -Action $act -Trigger $trg -Settings $set -User 'SYSTEM' -RunLevel Highest -Force | Out-Null
Start-ScheduledTask -TaskName 'QuantGuard-ProbeSwitch'
Say "5 done: QuantGuard-ProbeSwitch every 5 minutes as SYSTEM; script folder Admins/SYSTEM-only (post-checked); first run started, its result goes to $data\probe_switch.jsonl"

# ---- 6. close the non-admin token and verdict-inbox grants (Audit 12-01 18:37Z: remove grants only, reversible) ----
# quantgate (not an administrator, and no task or service runs as it) can read every forge token,
# auditor.token included, and write QuantBox\inbox\verdicts, whose drain re-posts any verdict file
# as the auditor. Both are standing grants with no consumer. Only quantgate's grants are removed.
$Tok = "$($cfg.tokens)".Trim()
$Inb = Join-Path $Root 'inbox\verdicts'
$Bak = Join-Path $Root 'acl_backup'
$null = New-Item -ItemType Directory -Force -Path $Bak
& icacls $Bak /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $Bak failed ($LASTEXITCODE)" }
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$acl6 = @()
foreach ($t in @(@{ name = 'box-tokens'; path = $Tok }, @{ name = 'inbox-verdicts'; path = $Inb })) {
    if (-not (Test-Path -LiteralPath $t.path)) { Say "6: $($t.path) absent, nothing to change"; continue }
    $bf = Join-Path $Bak "$($t.name)-$stamp.acl"
    & icacls $t.path /save $bf /T /C | Out-Null
    if ($LASTEXITCODE -or -not (Test-Path -LiteralPath $bf) -or (Get-Item -LiteralPath $bf).Length -eq 0) { Stop-Here "6: ACL backup of $($t.path) failed" }
    & icacls $t.path /remove:g quantgate /T /C | Out-Null
    if ($LASTEXITCODE) { Stop-Here "6: icacls /remove:g quantgate on $($t.path) failed ($LASTEXITCODE); backup $bf" }
    $acl6 += @{ path = $t.path; backup = $bf }
    Say "6: removed quantgate's grants on $($t.path) (recursive); backup $bf"
}
$adminSid = (New-Object Security.Principal.NTAccount('Administrator')).Translate([Security.Principal.SecurityIdentifier]).Value
$okSids = @('S-1-5-32-544', 'S-1-5-18', $adminSid)
$rd = [int]([Security.AccessControl.FileSystemRights]::ReadData)
foreach ($t in @(@{ path = $Tok; mask = $rd; what = 'read' }, @{ path = $Inb; mask = $wr; what = 'write' })) {
    if (-not (Test-Path -LiteralPath $t.path)) { continue }
    foreach ($it in @((Get-Item -LiteralPath $t.path)) + @(Get-ChildItem -LiteralPath $t.path -Recurse -Force)) {
        foreach ($r in (Get-Acl -LiteralPath $it.FullName).Access) {
            if ("$($r.AccessControlType)" -ne 'Allow') { continue }
            if ([int]$r.PropagationFlags -band [int][Security.AccessControl.PropagationFlags]::InheritOnly) { continue }
            $sid = $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
            if ((([int]$r.FileSystemRights) -band $t.mask) -and ($okSids -notcontains $sid)) { Stop-Here "6 post-check: $sid can $($t.what) $($it.FullName)" }
        }
    }
}
if ($rulesLog) {
    $row6 = @{ at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; class = 'ACL_TIGHTEN'; change = 'remove quantgate grants'
               targets = $acl6; by = 'FINAL_R29 step 6'; audit = 'Audit CLEAR 12-01 18:37Z (remove grants only, reversible)' } | ConvertTo-Json -Compress -Depth 4
    Add-Content -LiteralPath $rulesLog -Value $row6 -Encoding UTF8
}
Say "6 done: no identity outside Administrators, SYSTEM and Administrator can read the forge tokens or write inbox\verdicts (post-checked); rules-change row written"

# ---- 7. the guard refresh, armed now (acts only once forge LIVE contains 34d751ad43) ----
$GRDir = Join-Path $Root 'guard_refresh'
$null = New-Item -ItemType Directory -Force -Path $GRDir
& icacls $GRDir /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $GRDir failed ($LASTEXITCODE)" }
$grd = Join-Path $Root 'guard_refresh_data'
$null = New-Item -ItemType Directory -Force -Path $grd
& icacls $grd /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)(F)' '*S-1-5-18:(OI)(CI)(F)' | Out-Null
if ($LASTEXITCODE) { Stop-Here "icacls on $grd failed ($LASTEXITCODE)" }
$grs = Join-Path $GRDir 'guard_refresh_34d.ps1'
[IO.File]::WriteAllBytes($grs, [IO.File]::ReadAllBytes((Join-Path $Here 'guard_refresh_34d.ps1')))
if ((Get-Sha $grs) -ne $Pins['guard_refresh_34d.ps1']) { Stop-Here "post-check: $grs is not the cleared bytes" }
foreach ($t in @($GRDir, $grs)) {
    foreach ($r in (Get-Acl -LiteralPath $t).Access) {
        if ("$($r.AccessControlType)" -ne 'Allow') { continue }
        $sid = $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
        if ((([int]$r.FileSystemRights) -band $wr) -and (@('S-1-5-32-544', 'S-1-5-18') -notcontains $sid)) { Stop-Here "post-check: $sid can write $t" }
    }
}
$gAct = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$grs`""
$gTrg = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) -RepetitionInterval (New-TimeSpan -Minutes 5)
$gSet = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -StartWhenAvailable
Register-ScheduledTask -TaskName 'QuantGuard-GuardRefresh' -Action $gAct -Trigger $gTrg -Settings $gSet -User 'SYSTEM' -RunLevel Highest -Force | Out-Null
Say "7 done: QuantGuard-GuardRefresh every 5 minutes as SYSTEM (script sha256 $(Get-Sha $grs)); it waits for forge LIVE to contain 34d751ad43, then refreshes the guard tree; log $grd\guard_refresh.jsonl"

# ---- 8. read-only diagnosis of the adopter's exit 2 (changes nothing; never stops) ----
# Mirrors 4d61929c7 Adopt-And-Seal.ps1 -Pinned lines 97-117 (Audit 12-01 18:56Z MF1-MF3, S1).
try {
    $gA = Join-Path $Root 'guard\adopt'
    $gT = Join-Path $gA 'tree'
    $pt = Join-Path $gA 'python.txt'
    $aas = Join-Path $gT 'desks\mt5\scripts\Adopt-And-Seal.ps1'
    try {
        $art = Get-ScheduledTask -TaskName 'MT5-AdoptRelease' -ErrorAction Stop
        foreach ($a in @($art.Actions)) { Say "8: MT5-AdoptRelease action Execute=[$($a.Execute)] Arguments=[$($a.Arguments)] WorkingDirectory=[$($a.WorkingDirectory)]" }
        Say "8: MT5-AdoptRelease principal $($art.Principal.UserId) runlevel $($art.Principal.RunLevel); last result $((Get-ScheduledTaskInfo -TaskName 'MT5-AdoptRelease').LastTaskResult)"
    } catch { Say "8: MT5-AdoptRelease could not be read: $($_.Exception.Message)" }
    Say "8: Adopt-And-Seal.ps1 in the guard tree exists: $(Test-Path -LiteralPath $aas); python.txt exists: $(Test-Path -LiteralPath $pt)"
    if (Test-Path -LiteralPath $pt) {
        $ppy = (Get-Content -LiteralPath $pt -TotalCount 1).Trim()
        $full = ''; try { $full = [IO.Path]::GetFullPath($ppy) } catch { }
        $guardPrefix = (Join-Path $Root 'guard').TrimEnd('\').ToLowerInvariant() + '\'
        Say "8: python.txt names '$ppy' (full '$full'); exists: $(Test-Path -LiteralPath $ppy)"
        $cfgv = Join-Path (Split-Path -Parent (Split-Path -Parent $ppy)) 'pyvenv.cfg'
        if (Test-Path -LiteralPath $cfgv) { Say ("8: pyvenv.cfg: " + ((Get-Content -LiteralPath $cfgv) -join ' | ')) }
        if (-not $full.ToLowerInvariant().StartsWith($guardPrefix)) {
            Say "8: NOT RUN: the pinned interpreter is outside $guardPrefix"
        } elseif (Test-Path -LiteralPath $full) {
            $keys = @('QUANT_ADOPT_PINNED', 'PYTHONPATH', 'PYTHONSAFEPATH', 'PYTHONNOUSERSITE', 'PYTHONHOME', 'PYTHONSTARTUP', 'QUANT_LEDGER_ROOT', 'QUANT_PINNED_PYTHON', 'QUANT_GUARD_ROOT', 'GIT_CONFIG_PARAMETERS')
            $saved = @{}; foreach ($k in $keys) { $saved[$k] = [Environment]::GetEnvironmentVariable($k) }
            $pushed = $false
            try {
                $env:QUANT_ADOPT_PINNED = '1'; $env:PYTHONPATH = $gT; $env:PYTHONSAFEPATH = '1'; $env:PYTHONNOUSERSITE = '1'
                Remove-Item Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
                $env:QUANT_LEDGER_ROOT = 'C:\opt\quant'; $env:QUANT_PINNED_PYTHON = $full; $env:QUANT_GUARD_ROOT = $gT
                $env:GIT_CONFIG_PARAMETERS = "'core.hooksPath=NUL' 'core.fsmonitor=false' 'core.pager=' 'diff.external='"
                Push-Location 'C:\opt\quant'; $pushed = $true
                $ErrorActionPreference = 'Continue'
                $out = @(& $full -c "import sys, json; print(json.dumps([bool(getattr(sys.flags, 'safe_path', False)) and bool(getattr(sys, '_quant_pinned_fence', False))] + sys.path))" 2>$null)
                $prc = $LASTEXITCODE
                $ErrorActionPreference = 'Stop'
                $probe = ($out -join '')
                $sp = @(); try { $sp = @(ConvertFrom-Json -InputObject $probe) } catch { $sp = @() }
                $rootLow = 'c:\opt\quant\'
                $leak = @($sp | Select-Object -Skip 1 | Where-Object { "$_" -eq '' -or ("$_".TrimEnd('\') + '\').ToLowerInvariant().StartsWith($rootLow) })
                $verdict = $(if ($sp.Count -lt 1 -or $sp[0] -ne $true -or $leak.Count -gt 0) { 'WOULD EXIT 2' } else { 'PASSES' })
                Say "8: pinned probe $verdict (rc $prc; fence+safe_path $(if ($sp.Count) { $sp[0] } else { 'none' }); leaks $($leak.Count)): $probe"
            } finally {
                $ErrorActionPreference = 'Stop'
                if ($pushed) { Pop-Location }
                foreach ($k in $keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k]) }
            }
        }
    }
} catch { try { Say "8: diagnosis could not finish: $($_.Exception.Message)" } catch { } }

Say 'DONE: switch in place, the owner trust line is on #158, R28 done, verdicts staged, switch check and pin writer armed, token and verdict-inbox grants closed, guard refresh armed. The box takes it from here: bootstrap merges, then #158, then slim.'
'ALL DONE - nothing more is needed from you'
