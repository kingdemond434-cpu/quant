# runner.ps1 -- QuantGuard-Runner (SYSTEM, every 5 min). Audit design ruling 12-01 18:15Z (B) + file-channel
# ruling 19:45Z (C1-C5). It runs ONE kind of job: an Audit-CLEARed, hash-pinned PowerShell script.
#   job      C:\Users\Administrator\claude_jobs\inbox\<id>.json  {"id","script","sha256"}; script beside it.
#   checks   inbox writable only by Administrator / Administrators / SYSTEM (else nothing runs);
#            id and script name in a strict charset; script sha256 == job sha256;
#            sha256 not in the done ledger (single use, no replay);
#            verdict fetched at an exact commit of claude/final-r25 (commit logged):
#              runner_verdicts/<sha256>.json whose "sha256" equals it and "line" is exactly
#              "AUDIT CLEAR <sha256> runner-job"; GitHub unreachable -> nothing runs (fail closed).
#   run      the script is first copied into this runner's Admins/SYSTEM-only work folder and re-hashed,
#            then run from there: powershell -NoProfile -ExecutionPolicy Bypass -File; 60 min wall.
#   wait     a verdict not (yet) found at that commit leaves the job in inbox to retry (WAIT_VERDICT row);
#            every other refusal is permanent and moves the job to done\.
#   report   outbox\<id>.txt: verdict commit, exit code, output with token-like strings masked;
#            runner.jsonl row; the job moves to done\. A refused job moves to done\ with its reason.
# HOLD     claude_jobs\RUNNER_HOLD present -> nothing runs (set by the twin detector on any orphan verdict).
# It never edits a job, never runs anything else, and never touches its own folder or task (it cannot
# check what a script does; Audit's review of each script carries the C9/money REFUSE lists).
$ErrorActionPreference = 'Stop'
$Me     = 'C:\ProgramData\QuantBox\runner'
$Ledger = Join-Path $Me 'done_sha256.txt'
$J      = Join-Path $Me 'runner.jsonl'
$Work   = Join-Path $Me 'work'
$Ch     = 'C:\Users\Administrator\claude_jobs'
$In     = Join-Path $Ch 'inbox'; $Out = Join-Path $Ch 'outbox'; $Done = Join-Path $Ch 'done'
$Repo   = 'kingdemond434-cpu/quant'; $Branch = 'claude/final-r25'
function Row($o) {
    $o.at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; $line = ($o | ConvertTo-Json -Compress -Depth 4)
    Add-Content -LiteralPath $J -Value $line -Encoding UTF8
    # mirror for the twin detector (Audit 22:06Z cond. 2), readable without admin
    try { if (Test-Path -LiteralPath $Out) { Add-Content -LiteralPath (Join-Path $Out 'runner.jsonl') -Value $line -Encoding UTF8 } } catch { }
}
function Sha([string] $p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Mask([string] $s) {
    $s = $s -replace '(?i)(token|password|secret|authorization)\s*[:=]\s*\S+', '$1=<masked>'
    # long credential-like runs are masked; a 64-hex run (a sha256) is kept so reports stay auditable.
    # 40-hex runs stay masked: forge tokens are 40 hex, the same shape as a git sha.
    [regex]::Replace($s, '[A-Za-z0-9+/_\-]{32,}={0,2}', { param($m) if ($m.Value -match '^[0-9a-fA-F]{64}$') { $m.Value } else { '<masked>' } })
}
$mutex = New-Object Threading.Mutex($false, 'Global\QuantGuard-Runner')
if (-not $mutex.WaitOne(0)) { exit 0 }
try {
    if (-not (Test-Path -LiteralPath $In)) { exit 0 }
    # the twin detector (or anyone reviewing) stops every run by creating claude_jobs\RUNNER_HOLD
    if (Test-Path -LiteralPath (Join-Path $Ch 'RUNNER_HOLD')) { Row @{ ev = 'HOLD'; why = 'RUNNER_HOLD present: nothing runs until it is reviewed and removed' }; exit 0 }
    $adminSid = (New-Object Security.Principal.NTAccount('Administrator')).Translate([Security.Principal.SecurityIdentifier]).Value
    $okSids = @('S-1-5-32-544', 'S-1-5-18', $adminSid)
    $wr = [int]([Security.AccessControl.FileSystemRights]::WriteData -bor [Security.AccessControl.FileSystemRights]::AppendData -bor [Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership -bor [Security.AccessControl.FileSystemRights]::Delete)
    foreach ($p in @($Ch, $In)) {
        foreach ($r in (Get-Acl -LiteralPath $p).Access) {
            if ("$($r.AccessControlType)" -ne 'Allow') { continue }
            $sid = $r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
            if ((([int]$r.FileSystemRights) -band $wr) -and ($okSids -notcontains $sid)) { Row @{ ev = 'REFUSED_ALL'; why = "$sid can write $p" }; exit 0 }
        }
    }
    foreach ($d in @($Out, $Done, $Work)) { if (-not (Test-Path -LiteralPath $d)) { $null = New-Item -ItemType Directory -Force -Path $d } }
    $jobs = @(Get-ChildItem -LiteralPath $In -Filter '*.json' -File | Sort-Object LastWriteTimeUtc)
    if (-not $jobs.Count) { exit 0 }
    $used = @(); if (Test-Path -LiteralPath $Ledger) { $used = @([IO.File]::ReadAllLines($Ledger)) }
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $commit = $null
    try {
        $c = Invoke-RestMethod -UseBasicParsing -Uri "https://api.github.com/repos/$Repo/commits/$Branch" -Headers @{ 'User-Agent' = 'quantguard-runner'; Accept = 'application/vnd.github+json' }
        if ("$($c.sha)" -match '^[0-9a-f]{40}$') { $commit = "$($c.sha)" }
    } catch { }
    if (-not $commit) { Row @{ ev = 'WAIT'; why = 'GitHub unreachable: no verdict source; nothing runs' }; exit 0 }
    # one job per pass; a job waiting for its verdict is retried, so rotate by pass to keep others moving
    $job = $jobs[[int]((Get-Date).ToUniversalTime().Ticks / 3000000000) % $jobs.Count]
    $id = [IO.Path]::GetFileNameWithoutExtension($job.Name)
    $why = $null; $spec = $null; $transient = $false
    try { $spec = Get-Content -Raw -LiteralPath $job.FullName | ConvertFrom-Json } catch { $why = 'job json unreadable' }
    if (-not $why -and $id -notmatch '^[A-Za-z0-9_.-]{1,64}$') { $why = 'job id not in the strict charset' }
    if (-not $why -and "$($spec.id)" -ne $id) { $why = 'job id does not match its file name' }
    $sha = "$($spec.sha256)".ToLowerInvariant(); $scr = "$($spec.script)"
    if (-not $why -and $sha -notmatch '^[0-9a-f]{64}$') { $why = 'sha256 malformed' }
    if (-not $why -and $scr -notmatch '^[A-Za-z0-9_.-]{1,64}\.ps1$') { $why = 'script name not in the strict charset' }
    $src = Join-Path $In $scr
    if (-not $why -and -not (Test-Path -LiteralPath $src)) { $why = 'script missing from inbox' }
    if (-not $why -and (Sha $src) -ne $sha) { $why = 'script sha256 does not match the job' }
    if (-not $why -and $used -contains $sha) { $why = 'sha256 already run (single use)' }
    $vline = $null
    if (-not $why) {
        try {
            # raw.githubusercontent.com serves text/plain: parse the body ourselves
            $resp = Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/$Repo/$commit/runner_verdicts/$sha.json" -Headers @{ 'User-Agent' = 'quantguard-runner' }
            $v = $resp.Content | ConvertFrom-Json
            if ("$($v.sha256)".ToLowerInvariant() -ne $sha -or "$($v.line)" -cne "AUDIT CLEAR $sha runner-job") { $why = 'verdict is not an exact runner-job CLEAR for this sha' } else { $vline = "$($v.line)" }
        } catch { $why = "no verdict at $commit for this sha"; $transient = $true }
    }
    $stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
    $report = Join-Path $Out "$id.txt"
    if ($why) {
        [IO.File]::WriteAllText($report, "REFUSED $stamp`r`njob $id`r`nreason: $why`r`nverdict commit $commit`r`n")
        if ($transient) {   # the verdict may not be published yet: leave the job to retry next pass
            Row @{ ev = 'WAIT_VERDICT'; id = $id; sha256 = $sha; why = $why; commit = $commit }
            exit 0
        }
        Row @{ ev = 'REFUSED'; id = $id; sha256 = $sha; why = $why; commit = $commit }
        Move-Item -LiteralPath $job.FullName -Destination (Join-Path $Done "$id.$stamp.json") -Force
        exit 0
    }
    $w = Join-Path $Work "$id.$stamp.ps1"
    [IO.File]::WriteAllBytes($w, [IO.File]::ReadAllBytes($src))
    if ((Sha $w) -ne $sha) { Row @{ ev = 'REFUSED'; id = $id; why = 'work copy hash changed' }; exit 0 }
    Add-Content -LiteralPath $Ledger -Value $sha
    Row @{ ev = 'RUN'; id = $id; sha256 = $sha; commit = $commit; verdict = $vline }
    $o = Join-Path $Work "$id.$stamp.out.txt"
    $p = Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$w`"") -RedirectStandardOutput $o -RedirectStandardError "$o.err" -PassThru
    if (-not $p.WaitForExit(3600000)) { & taskkill.exe /T /F /PID $p.Id 2>&1 | Out-Null; $rc = 'TIMEOUT' } else { $rc = $p.ExitCode }
    $txt = ''; foreach ($f in @($o, "$o.err")) { if (Test-Path -LiteralPath $f) { $txt += [IO.File]::ReadAllText($f) } }
    [IO.File]::WriteAllText($report, "RAN $stamp`r`njob $id sha256 $sha`r`nverdict commit $commit`r`nexit $rc`r`n----`r`n" + (Mask $txt))
    Row @{ ev = 'DONE'; id = $id; sha256 = $sha; rc = "$rc" }
    Move-Item -LiteralPath $job.FullName -Destination (Join-Path $Done "$id.$stamp.json") -Force
} finally { $mutex.ReleaseMutex() }
