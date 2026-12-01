# probe_switch_check.ps1 -- THE PROBE-TIER SWITCH CHECK (Audit CLEAR 2026-12-01, two-sided).
# Runs as SYSTEM every 5 minutes (task QuantGuard-ProbeSwitch, installed by FINAL_R29).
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
#            C:\ProgramData\QuantBox\probe_switch\probe_switch.jsonl and the latest state to
#            desks\mt5\reports\PROBE_SWITCH.json (a box report path).
# A later CLEARed head adds its pair to $Allowed only through its own reviewed packet.
# It never touches a position, a task or any other file.
$ErrorActionPreference = 'Stop'
$Live   = 'C:\opt\quant'
$Py     = 'C:\Program Files\Python314\python.exe'
$Dir    = 'C:\ProgramData\QuantBox\probe_switch'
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
$G  = @('-c', 'safe.directory=*', '-c', 'core.hooksPath=NUL', '-c', 'core.fsmonitor=false')

function Now { return (Get-Date).ToUniversalTime().ToString('s') + 'Z' }
function Blob([string] $rel) {
    $p = Join-Path $Live ($rel -replace '/', '\')
    if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { return $null }
    # the blob git would store for the working file (the repository's own filters applied)
    $h = @(& git @G -C $Live hash-object -- $rel 2>$null)
    if ($LASTEXITCODE -ne 0 -or $h.Count -ne 1 -or "$($h[0])" -notmatch '^[0-9a-f]{40}$') { return 'UNREADABLE' }
    return "$($h[0])"
}
function Emit([hashtable] $row) {
    $row['at'] = Now
    $line = ($row | ConvertTo-Json -Compress -Depth 4)
    Add-Content -LiteralPath $Jsonl -Value $line -Encoding UTF8
    try { [IO.File]::WriteAllText($Report, ($row | ConvertTo-Json -Depth 4), $U8) } catch { }
}
function Has-Marker {
    if (-not (Test-Path -LiteralPath $Switch -PathType Leaf)) { return $false }
    $t = [IO.File]::ReadAllText($Switch)
    return ($t.Trim() -eq $Marker)
}
function Make-Switch { [IO.File]::WriteAllText($Switch, "$Marker`n", $U8) }
function Immutable-Ok {
    $p = Start-Process -FilePath $Py -ArgumentList @('scripts\check_immutable_evaluator.py') -WorkingDirectory $Live `
        -NoNewWindow -PassThru -RedirectStandardOutput (Join-Path $Dir 'immutable.out') -RedirectStandardError (Join-Path $Dir 'immutable.err')
    if (-not $p.WaitForExit(600000)) { try { $p.Kill() } catch { }; return $false }
    return ($p.ExitCode -eq 0)
}

$null = New-Item -ItemType Directory -Force -Path $Dir
$st = @{ removed_by_check = $false }
if (Test-Path -LiteralPath $State) {
    try { $o = Get-Content -Raw -LiteralPath $State | ConvertFrom-Json; $st.removed_by_check = [bool]$o.removed_by_check } catch { }
}
$pt = Blob $PT; $adm = Blob $ADM
$present = Test-Path -LiteralPath $Switch -PathType Leaf
$marked = Has-Marker
$pair = $null
foreach ($a in $Allowed) { if ($pt -eq $a.pt -and $adm -eq $a.adm) { $pair = $a } }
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
        if (Immutable-Ok) {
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
