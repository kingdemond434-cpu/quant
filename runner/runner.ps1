# runner.ps1 -- QuantGuard-Runner (SYSTEM, every 5 min). Audit design ruling 12-01 18:15Z (B) + file-channel
# ruling 19:45Z (C1-C5) + second read 22:09Z (H1 residual, M1-M5, L1-L8). ONE job kind: an Audit-CLEARed,
# hash-pinned PowerShell script.
#   job      C:\Users\Administrator\claude_jobs\inbox\<id>.json  {"id","script","sha256"}; script beside it.
#   checks   the channel folders (claude_jobs, inbox, outbox, done) and their parents: owner and every write-capable
#            Allow ACE must be Administrator / Administrators / SYSTEM (else nothing runs); the runner folder and its
#            parent likewise Administrators / SYSTEM; this script re-hashes itself against runner.sha256 (installed
#            beside it); strict \z-anchored charsets; script sha256 == job sha256; not in the done ledger.
#   verdict  fetched by numeric repository id (no repo-jacking) at the exact current commit of claude/final-r25
#            (commit logged): runner_verdicts/<sha256>.json with "sha256" equal and "line" exactly
#            "AUDIT CLEAR <sha256> runner-job". GitHub unreachable or verdict absent -> the job waits (WAIT_VERDICT).
#            RESIDUAL RISK (second read H1, accepted by Audit 19:45Z/22:07Z): the verdict is not signed; anyone able
#            to push that branch can mint one. Mitigation: twin detector (every verdict ever added must equal Audit's
#            twin) + RUNNER_HOLD.
#   run      copied into the Admins/SYSTEM-only work folder, re-hashed, run with the full-path Windows PowerShell,
#            60-min wall (process tree killed on timeout).
#   report   outbox\<id>.txt, runner.jsonl rows (also mirrored to outbox\runner.jsonl and state-outbox\runner\),
#            job moved to done\. Every unexpected error is caught and logged (ERROR row) and the job is moved to done.
# HOLD     claude_jobs\RUNNER_HOLD present -> nothing runs.
# Jobs run as SYSTEM and could alter this runner: only Audit's review of each script stops that (design caveat).
$ErrorActionPreference = 'Stop'
$Me     = 'C:\ProgramData\QuantBox\runner'
$Ledger = Join-Path $Me 'done_sha256.txt'
$J      = Join-Path $Me 'runner.jsonl'
$Work   = Join-Path $Me 'work'
$SO     = 'C:\ProgramData\QuantBox\state-outbox\runner'
$Ch     = 'C:\Users\Administrator\claude_jobs'
$In     = Join-Path $Ch 'inbox'; $Out = Join-Path $Ch 'outbox'; $Done = Join-Path $Ch 'done'
$RepoId = '1304776530'; $Branch = 'claude/final-r25'
$PS     = Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe'
$Api    = "https://api.github.com/repositories/$RepoId"
function Row($o) {
    $o.at = (Get-Date).ToUniversalTime().ToString('s') + 'Z'; $line = ($o | ConvertTo-Json -Compress -Depth 4)
    Add-Content -LiteralPath $J -Value $line -Encoding UTF8
    foreach ($m in @($SO, $Out)) { try { if (Test-Path -LiteralPath $m) { Add-Content -LiteralPath (Join-Path $m 'runner.jsonl') -Value $line -Encoding UTF8 } } catch { } }
}
function Sha([string] $p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() }
function Mask([string] $s) {
    $s = [regex]::Replace($s, '(?i)("?(?:token|password|passwd|pwd|secret|api[_-]?key|authorization|bearer)"?\s*[:=]?\s*)("[^"]*"|\S+(?:\s+\S+)?)', '$1<masked>')
    # long credential-like runs are masked; a 64-hex run (a sha256) is kept. 40-hex runs stay masked (forge tokens).
    [regex]::Replace($s, '[A-Za-z0-9+/_\-]{24,}={0,2}', { param($m) if ($m.Value -cmatch '\A[0-9a-f]{64}\z') { $m.Value } else { '<masked>' } })
}
function Sid($ref) { $ref.Translate([Security.Principal.SecurityIdentifier]).Value }
$wr = [int]([Security.AccessControl.FileSystemRights]::WriteData -bor [Security.AccessControl.FileSystemRights]::AppendData -bor
            [Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership -bor
            [Security.AccessControl.FileSystemRights]::Delete -bor [Security.AccessControl.FileSystemRights]::DeleteSubdirectoriesAndFiles)
# a parent only needs to stop rename/delete/re-ACL of its child; a leaf must stop any write
$pm = [int]([Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership -bor
            [Security.AccessControl.FileSystemRights]::Delete -bor [Security.AccessControl.FileSystemRights]::DeleteSubdirectoriesAndFiles)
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
$mutex = New-Object Threading.Mutex($false, 'Global\QuantGuard-Runner')
if (-not $mutex.WaitOne(0)) { exit 0 }
$job = $null; $id = $null
try {
    if (-not (Test-Path -LiteralPath $In)) { exit 0 }
    $adminSid = Sid (New-Object Security.Principal.NTAccount('Administrator'))
    $okCh = @('S-1-5-32-544', 'S-1-5-18', $adminSid); $okMe = @('S-1-5-32-544', 'S-1-5-18', 'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464')
    # self-check: this script must be the installed, pinned bytes
    $pin = Join-Path $Me 'runner.sha256'
    if (-not (Test-Path -LiteralPath $pin) -or (Sha $MyInvocation.MyCommand.Path) -ne ([IO.File]::ReadAllText($pin).Trim())) { Row @{ ev = 'REFUSED_ALL'; why = 'runner self-hash does not match runner.sha256' }; exit 0 }
    foreach ($d in @($Out, $Done)) { if (-not (Test-Path -LiteralPath $d)) { $null = New-Item -ItemType Directory -Path $d } }
    $g = Guard (Split-Path -Parent $Ch) $okCh $pm; if ($g) { Row @{ ev = 'REFUSED_ALL'; why = $g }; exit 0 }
    foreach ($p in @($Ch, $In, $Out, $Done)) { $g = Guard $p $okCh $wr; if ($g) { Row @{ ev = 'REFUSED_ALL'; why = $g }; exit 0 } }
    $g = Guard (Split-Path -Parent $Me) $okMe $pm; if ($g) { Row @{ ev = 'REFUSED_ALL'; why = $g }; exit 0 }
    $g = Guard $Me $okMe $wr; if ($g) { Row @{ ev = 'REFUSED_ALL'; why = $g }; exit 0 }
    if (Test-Path -LiteralPath (Join-Path $Ch 'RUNNER_HOLD')) { Row @{ ev = 'HOLD'; why = 'RUNNER_HOLD present: nothing runs until it is reviewed and removed' }; exit 0 }
    foreach ($d in @($Work, $SO)) { if (-not (Test-Path -LiteralPath $d)) { $null = New-Item -ItemType Directory -Force -Path $d } }
    $jobs = @(Get-ChildItem -LiteralPath $In -Filter '*.json' -File | Sort-Object LastWriteTimeUtc)
    if (-not $jobs.Count) { exit 0 }
    $used = @(); if (Test-Path -LiteralPath $Ledger) { $used = @([IO.File]::ReadAllLines($Ledger)) }
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $H = @{ 'User-Agent' = 'quantguard-runner'; Accept = 'application/vnd.github+json' }
    $commit = $null
    try { $cc = (Invoke-WebRequest -UseBasicParsing -Uri "$Api/commits/$Branch" -Headers $H).Content; if ($cc -is [byte[]]) { $cc = [Text.Encoding]::UTF8.GetString($cc) }; $c = "$cc" | ConvertFrom-Json; if ("$($c.sha)" -cmatch '\A[0-9a-f]{40}\z') { $commit = "$($c.sha)" } } catch { }
    if (-not $commit) { Row @{ ev = 'WAIT'; why = 'GitHub unreachable: no verdict source; nothing runs' }; exit 0 }
    # one job per pass, rotated by pass so a job waiting for its verdict cannot block the others
    $job = $jobs[[int]((Get-Date).ToUniversalTime().Ticks / 3000000000) % $jobs.Count]
    $id = [IO.Path]::GetFileNameWithoutExtension($job.Name)
    $why = $null; $spec = $null; $transient = $false
    try { $spec = Get-Content -Raw -LiteralPath $job.FullName | ConvertFrom-Json } catch { $why = 'job json unreadable' }
    if (-not $why -and $id -cnotmatch '\A[A-Za-z0-9_.-]{1,64}\z') { $why = 'job id not in the strict charset' }
    if (-not $why -and "$($spec.id)" -cne $id) { $why = 'job id does not match its file name' }
    $sha = "$($spec.sha256)"; $scr = "$($spec.script)"
    if (-not $why -and $sha -cnotmatch '\A[0-9a-f]{64}\z') { $why = 'sha256 malformed (lower-case hex only)' }
    if (-not $why -and $scr -cnotmatch '\A[A-Za-z0-9_.-]{1,64}\.ps1\z') { $why = 'script name not in the strict charset' }
    $src = Join-Path $In $scr
    if (-not $why -and -not (Test-Path -LiteralPath $src -PathType Leaf)) { $why = 'script missing from inbox' }
    if (-not $why -and (Sha $src) -ne $sha) { $why = 'script sha256 does not match the job' }
    if (-not $why -and $used -contains $sha) { $why = 'sha256 already run (single use)' }
    $vline = $null
    if (-not $why) {
        try {
            $RawHdr = @{ 'User-Agent' = 'quantguard-runner'; Accept = 'application/vnd.github.raw' }
            $vc = (Invoke-WebRequest -UseBasicParsing -Uri "$Api/contents/runner_verdicts/$sha.json?ref=$commit" -Headers $RawHdr).Content
            # PS 5.1 returns byte[] for a vendor content type it does not know as text; decode explicitly
            if ($vc -is [byte[]]) { $vc = [Text.Encoding]::UTF8.GetString($vc) }
            $v = "$vc" | ConvertFrom-Json
            if ("$($v.sha256)" -cne $sha -or "$($v.line)" -cne "AUDIT CLEAR $sha runner-job") { $why = 'verdict is not an exact runner-job CLEAR for this sha' } else { $vline = "$($v.line)" }
        } catch { $why = "no verdict at $commit for this sha"; $transient = $true }
    }
    $stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
    $report = Join-Path $Out "$id.txt"
    if ($why) {
        if ($transient) { Row @{ ev = 'WAIT_VERDICT'; id = $id; sha256 = $sha; why = $why; commit = $commit }; exit 0 }
        [IO.File]::WriteAllText($report, "REFUSED $stamp`r`njob $id`r`nreason: $why`r`nverdict commit $commit`r`n")
        Row @{ ev = 'REFUSED'; id = $id; sha256 = $sha; why = $why; commit = $commit }
        Move-Item -LiteralPath $job.FullName -Destination (Join-Path $Done "$id.$stamp.json") -Force
        exit 0
    }
    $w = Join-Path $Work "$id.$stamp.ps1"
    [IO.File]::WriteAllBytes($w, [IO.File]::ReadAllBytes($src))
    if ((Sha $w) -ne $sha) { throw 'work copy hash changed' }
    Add-Content -LiteralPath $Ledger -Value $sha
    Row @{ ev = 'RUN'; id = $id; sha256 = $sha; commit = $commit; verdict = $vline }
    $o = Join-Path $Work "$id.$stamp.out.txt"
    $p = Start-Process -FilePath $PS -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$w`"") -RedirectStandardOutput $o -RedirectStandardError "$o.err" -PassThru
    $null = $p.Handle
    if (-not $p.WaitForExit(3600000)) { try { $null = & "$env:WINDIR\System32\cmd.exe" /c "$env:WINDIR\System32\taskkill.exe /T /F /PID $($p.Id) >nul 2>&1" } catch { }; Start-Sleep -Seconds 5; $rc = 'TIMEOUT' } else { $p.WaitForExit(); $rc = $p.ExitCode }
    $txt = ''
    foreach ($f in @($o, "$o.err")) { try { if (Test-Path -LiteralPath $f) { $txt += [IO.File]::ReadAllText($f) } } catch { $txt += "`r`n[could not read $f]" } }
    [IO.File]::WriteAllText($report, "RAN $stamp`r`njob $id sha256 $sha`r`nverdict commit $commit`r`nexit $rc`r`n----`r`n" + (Mask $txt))
    foreach ($f in @($o, "$o.err")) { Remove-Item -LiteralPath $f -Force -ErrorAction SilentlyContinue }
    Row @{ ev = 'DONE'; id = $id; sha256 = $sha; rc = "$rc" }
    Move-Item -LiteralPath $job.FullName -Destination (Join-Path $Done "$id.$stamp.json") -Force
} catch {
    $e = "$($_.Exception.Message)"
    try { Row @{ ev = 'ERROR'; id = $id; why = (Mask $e) } } catch { }
    try { if ($job -and (Test-Path -LiteralPath $job.FullName)) { Move-Item -LiteralPath $job.FullName -Destination (Join-Path $Done ("$id.error." + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ') + '.json')) -Force } } catch { }
} finally { $mutex.ReleaseMutex() }
