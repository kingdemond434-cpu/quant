# probe_switch_check.ps1 -- THE PROBE-TIER SWITCH CHECK (Audit CLEAR 2026-12-01, two-sided).
# Runs as SYSTEM every 5 minutes (task QuantGuard-ProbeSwitch, installed by FINAL_R29), from a folder
# only Administrators and SYSTEM can write. Audit MF2 ruling (a): SYSTEM with python -I and a 10-minute
# limit, the evaluator only on the REMOVE path -- the trust level MT5-Hourly already runs at.
#
# WHY. The live merge 34d751ad43 carries the probe tier (desks/mt5/research/probe_tier.py) without
# its rollover and fill gates; those arrive with one-door slim (admissibility.py). Until the gates
# are byte-verified live, desks/mt5/data/PROBE_TIER_OFF must exist. Once they are, the switch must
# go, or the tier stays dark and costs growth every day.
#
# RULES (Audit 12-01 16:29Z, conditions 1-5):
#   CREATE   probe_tier.py present and admissibility.py absent, switch absent -> create it with
#            the MARKER line.
#   REMOVE   only a switch carrying the MARKER, and only when probe_tier.py AND admissibility.py
#            in the live tree both hash to ONE allow-listed CLEARed head's blobs AND
#            scripts/check_immutable_evaluator.py exits 0. A switch without the marker is
#            never touched.
#   RE-CREATE after a removal by this check, if either file drifts from every listed pair.
#   REPORT   every create / remove / re-create / refusal, with the blob shas, to
#            C:\ProgramData\QuantBox\probe_switch_data\probe_switch.jsonl; the latest state to
#            desks\mt5\reports\PROBE_SWITCH.json and, scrubbed (no host, account or money), to
#            the box outbox the cloud reads: <state_outbox>\probe_switch\PROBE_SWITCH.json.
# BLOBS are computed natively (SHA1 over 'blob <len>\0' + the raw bytes): no git call, so no
# repository filter or config can run code here (Audit MF1). A file whose raw bytes match no pair
# but whose LF-normalized bytes do is reported as CRLF_MISMATCH and the switch stays.
# A later CLEARed head adds its pair to $Allowed only through its own reviewed packet.
# It never touches a position, a task or any other file.
$ErrorActionPreference = 'Stop'
$Live   = 'C:\opt\quant'
$Py     = 'C:\Program Files\Python314\python.exe'
$Dir    = 'C:\ProgramData\QuantBox\probe_switch_data'
$Outbox = 'C:\ProgramData\QuantBox\state-outbox'
$Jsonl  = Join-Path $Dir 'probe_switch.jsonl'
$State  = Join-Path $Dir 'state.json'
$Switch = Join-Path $Live 'desks\mt5\data\PROBE_TIER_OFF'
$Report = Join-Path $Live 'desks\mt5\reports\PROBE_SWITCH.json'
$PT     = 'desks/mt5/research/probe_tier.py'
$ADM    = 'desks/mt5/research/admissibility.py'
$Marker = 'PROBE_TIER_OFF by the R29 probe switch check (Audit CLEAR 2026-12-01): the probe tier stays off until the one-door gates are byte-verified live.'
#: allow-listed CLEARed heads: blob shas of admissibility.py and probe_tier.py at that head
$Allowed = @(
    @{ head = 'ceb0852b3094b1cff8c67d7abddabf7d4f8f5a88'; adm = 'b237a55f9aa39b8d08085d7b445261d32ea90974'; pt = 'ed4251844310aefb4b69f0886cb0bb0aa1d9371d' }
)
$U8 = New-Object Text.UTF8Encoding($false)

function Now { return (Get-Date).ToUniversalTime().ToString('s') + 'Z' }
function Blob-Of([byte[]] $b) {
    $hdr = [Text.Encoding]::ASCII.GetBytes("blob $($b.Length)")
    $all = New-Object byte[] ($hdr.Length + 1 + $b.Length)
    [Array]::Copy($hdr, 0, $all, 0, $hdr.Length)
    $all[$hdr.Length] = 0
    [Array]::Copy($b, 0, $all, $hdr.Length + 1, $b.Length)
    $sha = [Security.Cryptography.SHA1]::Create()
    return (($sha.ComputeHash($all) | ForEach-Object { $_.ToString('x2') }) -join '')
}
function Blob([string] $rel) {
    # (raw blob id, LF-normalized blob id) of the working file; $null when absent
    $p = Join-Path $Live ($rel -replace '/', '\')
    if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { return $null }
    try { $b = [IO.File]::ReadAllBytes($p) } catch { return @('UNREADABLE', 'UNREADABLE') }
    $lf = New-Object Collections.Generic.List[byte]
    for ($i = 0; $i -lt $b.Length; $i++) {
        if ($b[$i] -eq 13 -and ($i + 1) -lt $b.Length -and $b[$i + 1] -eq 10) { continue }
        $lf.Add($b[$i])
    }
    return @((Blob-Of $b), (Blob-Of $lf.ToArray()))
}
function Emit([hashtable] $row) {
    $row['at'] = Now
    $line = ($row | ConvertTo-Json -Compress -Depth 4)
    Add-Content -LiteralPath $Jsonl -Value $line -Encoding UTF8
    try { [IO.File]::WriteAllText($Report, ($row | ConvertTo-Json -Depth 4), $U8) } catch { }
    try {
        $ob = Join-Path $Outbox 'probe_switch'
        $null = New-Item -ItemType Directory -Force -Path $ob
        $scrub = [ordered]@{ at = $row['at']; action = $row['action']; why = $row['why']
                             probe_tier_blob = $row['probe_tier_blob']; admissibility_blob = $row['admissibility_blob']
                             switch_present = $row['switch_present']; switch_marked = $row['switch_marked']; allowed_head = $row['allowed_head'] }
        [IO.File]::WriteAllText((Join-Path $ob 'PROBE_SWITCH.json'), ($scrub | ConvertTo-Json -Depth 3), $U8)
    } catch { }
}
function Has-Marker {
    if (-not (Test-Path -LiteralPath $Switch -PathType Leaf)) { return $false }
    $t = [IO.File]::ReadAllText($Switch)
    return ($t.Trim() -eq $Marker)
}
function Make-Switch { [IO.File]::WriteAllText($Switch, "$Marker`n", $U8) }
$script:ImmRc = $null
function Immutable-Ok {
    $p = Start-Process -FilePath $Py -ArgumentList @('-I', "`"$(Join-Path $Live 'scripts\check_immutable_evaluator.py')`"") -WorkingDirectory $Dir `
        -NoNewWindow -PassThru -RedirectStandardOutput (Join-Path $Dir 'immutable.out') -RedirectStandardError (Join-Path $Dir 'immutable.err')
    if (-not $p.WaitForExit(600000)) { try { $p.Kill() } catch { }; $script:ImmRc = 'TIMEOUT'; return $false }
    $script:ImmRc = $p.ExitCode
    return ($p.ExitCode -eq 0)
}

$null = New-Item -ItemType Directory -Force -Path $Dir
$st = @{ removed_by_check = $false }
if (Test-Path -LiteralPath $State) {
    try { $o = Get-Content -Raw -LiteralPath $State | ConvertFrom-Json; $st.removed_by_check = [bool]$o.removed_by_check } catch { }
}
$ptb = Blob $PT; $admb = Blob $ADM
$pt = $(if ($ptb) { $ptb[0] } else { $null }); $adm = $(if ($admb) { $admb[0] } else { $null })
$present = Test-Path -LiteralPath $Switch -PathType Leaf
$marked = Has-Marker
$pair = $null; $crlf = $null
foreach ($a in $Allowed) {
    if ($pt -eq $a.pt -and $adm -eq $a.adm) { $pair = $a }
    elseif ($ptb -and $admb -and $ptb[1] -eq $a.pt -and $admb[1] -eq $a.adm) { $crlf = $a }
}
$ev = @{ probe_tier_blob = $pt; admissibility_blob = $adm; switch_present = $present; switch_marked = $marked; allowed_head = $(if ($pair) { $pair.head } else { $null }) }

if (-not $pt) {
    $ev['action'] = 'NONE'; $ev['why'] = 'probe_tier.py absent: the switch is inert'
} elseif ($pt -eq 'UNREADABLE' -or $adm -eq 'UNREADABLE') {
    if (-not $present) { Make-Switch; $ev['action'] = 'CREATE'; $ev['why'] = 'a blob could not be read: fail safe' }
    else { $ev['action'] = 'NONE'; $ev['why'] = 'a blob could not be read; the switch stays' }
} elseif (-not $adm) {
    if (-not $present) { Make-Switch; $ev['action'] = 'CREATE'; $ev['why'] = 'probe_tier.py present, admissibility.py absent' }
    else { $ev['action'] = 'NONE'; $ev['why'] = 'gates absent; the switch stays' }
} elseif ($pair) {
    if ($present -and $marked) {
        $ok = Immutable-Ok
        $ev['immutable_rc'] = $script:ImmRc
        $ev['immutable_script_sha256'] = (Get-FileHash -LiteralPath (Join-Path $Live 'scripts\check_immutable_evaluator.py') -Algorithm SHA256).Hash.ToLower()
        if ($ok) {
            Remove-Item -LiteralPath $Switch -Force
            $st.removed_by_check = $true
            $ev['action'] = 'REMOVE'; $ev['why'] = "both blobs equal CLEARed head $($pair.head) and check_immutable_evaluator is OK"
        } else {
            $ev['action'] = 'REFUSE_REMOVE'; $ev['why'] = 'blobs match but check_immutable_evaluator is not OK; the switch stays'
        }
    } elseif ($present) {
        $ev['action'] = 'NONE'; $ev['why'] = 'a switch without the marker: never touched by this check'
    } else {
        $ev['action'] = 'NONE'; $ev['why'] = "gates live at CLEARed head $($pair.head); no switch"
    }
} elseif ($crlf) {
    if (-not $present) { Make-Switch; $ev['action'] = $(if ($st.removed_by_check) { 'RECREATE' } else { 'CREATE' }); $st.removed_by_check = $false }
    else { $ev['action'] = 'NONE' }
    $ev['why'] = "CRLF_MISMATCH: the files equal CLEARed head $($crlf.head) only after CRLF->LF; raw bytes differ, so the switch stays"
} else {
    # both files present, but no allow-listed pair matches: drift (or a head not yet listed)
    if (-not $present) {
        Make-Switch
        $ev['action'] = $(if ($st.removed_by_check) { 'RECREATE' } else { 'CREATE' })
        $ev['why'] = 'probe_tier.py / admissibility.py match no allow-listed CLEARed pair'
        $st.removed_by_check = $false
    } else {
        $ev['action'] = 'NONE'; $ev['why'] = 'no allow-listed pair matches; the switch stays'
    }
}
[IO.File]::WriteAllText($State, (@{ removed_by_check = $st.removed_by_check; at = (Now) } | ConvertTo-Json -Compress), $U8)
Emit $ev
"$($ev['action']): $($ev['why'])"
