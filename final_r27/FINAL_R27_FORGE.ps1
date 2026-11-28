# FINAL_R27_FORGE.ps1 -- zuck's own act (run elevated). Repairs the box forge's object store
# ADDITIVELY and re-queues the LIVE merge. THREE PARTS, in this fixed order; if any check fails it
# stops before every later part.
#
# WHY. Since about 2026-11-24 the forge's Gitea cannot read its own live-branch head:
#   gitea.log 2026-11-28 11:45Z "GetDiffShortStat: object does not exist [id: a301e334c2d2...]",
#   "MergeBase ... failed -> 500". The objects sit in one 1.79 GB pack (pack-396d2f0b...) whose
#   .pack was rewritten 2026-11-24 23:30Z while its .idx dates from 11-19, and whose ACL differs
#   from its nine siblings. So the LIVE merge 34d751ad43 import was refused ("pack has 49
#   unresolved deltas"), status posts return 500 and the seal/promotion never lands.
#   The loop's own C:\ProgramData\QuantBox\forge\mirror.git is intact (fsck clean) and holds
#   1,180 of the forge's 1,181 ref tips, including a301e334, master and production.
#
#   A. RESTORE (add only). Copy mirror.git's pack files and loose objects into the forge
#      repository, skipping any name already there (packs and loose objects are named by their
#      own hash). Nothing in the forge is deleted, moved or rewritten: pack-396d2f0b and every
#      other file stay exactly as they are (evidence). Git and Gitea read an object from any pack
#      that holds it, so the unreadable pack stops mattering. New files inherit the folder ACL.
#   B. VERIFY. The forge repository must now read a301e334 and walk the live branch, and
#      fsck --connectivity-only must report at most the one known-missing old tag
#      (refs/tags/release/20261018T145001Z-c901286debf8). Otherwise it stops.
#   C. RE-QUEUE the LIVE merge (zuck's yes 2026-11-27 23:25:45Z). Copy the refused packet from
#      inbox\refused back into the inbox root, after checking both files are the pinned bytes.
#      The refused copy stays where it is. Audit's CLEAR verdict is already waiting in
#      inbox\verdicts and posts itself once the PR opens.
#
# It touches no task, no ACL, no live position, no file in the live tree and nothing in
# mirror.git (read only). It takes no switches. Log: C:\ProgramData\QuantBox\final_r27_forge.log
$ErrorActionPreference = 'Stop'
$Log    = 'C:\ProgramData\QuantBox\final_r27_forge.log'
$Forge  = 'C:\ProgramData\QuantBox\forge\repos\quant\quant.git'
$Mirror = 'C:\ProgramData\QuantBox\forge\mirror.git'
$Inbox  = 'C:\ProgramData\QuantBox\inbox'
$Live   = 'claude/llm-auto-upgrade-verify-gcjac3'
$LiveHead = 'a301e334c2d219444e0a99456c6e441022060ee0'
$KnownMissing = 'd3de62ed50172e894c9d67f11226c913124f9d51'
$Pins = [ordered]@{
    'live-merge-r25.bundle' = 'faee219570173302c896b885a799a051cbe4d0947963e8931040423b07972d07'
    'live-merge-r25.json'   = 'ca9181ea9501c595c42d24a44ba073e4930616f556b253b63814fd906b0326b7'
}
function Say([string] $m) { $l = '{0}  {1}' -f (Get-Date).ToUniversalTime().ToString('s'), $m; Add-Content -LiteralPath $Log -Value $l; $l }
function Stop-Here([string] $m) { Say "STOPPED: $m"; exit 1 }
function Get-Sha([string] $p) { return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() }
# Native git through cmd, so its stderr never becomes a terminating PowerShell error (PS 5.1).
function Git-Out([string] $repo, [string] $gitArgs) {
    $out = @(cmd /d /c "git -c safe.directory=* -c core.hooksPath=NUL -c core.fsmonitor=false -C `"$repo`" $gitArgs 2>&1" | ForEach-Object { "$_" })
    return @{ rc = $LASTEXITCODE; out = $out }
}
function Test-Obj([string] $repo, [string] $sha) { $r = Git-Out $repo "cat-file -t $sha"; return ($r.rc -eq 0 -and "$($r.out | Select-Object -Last 1)".Trim() -eq 'commit') }

# ---- inputs ----
$me = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'run this from an elevated (Run as administrator) window' }
foreach ($d in @($Forge, $Mirror, $Inbox, (Join-Path $Forge 'objects\pack'), (Join-Path $Inbox 'refused'))) {
    if (-not (Test-Path -LiteralPath $d -PathType Container)) { Stop-Here "no folder $d" }
}
# The live ref, read from the ref files themselves (the object behind it may be unreadable).
$raw = ''
$loose = Join-Path $Forge "refs\heads\$($Live -replace '/', '\')"
$packed = Join-Path $Forge 'packed-refs'
if (Test-Path -LiteralPath $loose) { $raw = "$(Get-Content -Raw -LiteralPath $loose)".Trim() }
elseif (Test-Path -LiteralPath $packed) {
    $hit = @(Get-Content -LiteralPath $packed | Where-Object { $_ -match " refs/heads/$([regex]::Escape($Live))$" })
    if ($hit.Count -eq 1) { $raw = $hit[0].Split(' ')[0] }
}
if ($raw -ne $LiveHead) { Stop-Here "the forge's live branch reads '$raw', not $LiveHead; this act was built for that state" }
if (-not (Test-Obj $Mirror $LiveHead)) { Stop-Here "mirror.git does not hold $LiveHead" }
$fm = Git-Out $Mirror 'fsck --connectivity-only --no-dangling --no-progress'
if ($fm.rc -ne 0 -or @($fm.out | Where-Object { $_ }).Count -gt 0) { Stop-Here "mirror.git is not connectivity-clean (rc $($fm.rc)): $($fm.out | Select-Object -First 3)" }
$before = Test-Obj $Forge $LiveHead
Say "inputs ok: elevated; mirror.git holds $LiveHead and is connectivity-clean; forge reads it now: $before"

# ---- A. restore: copy mirror.git's packs and loose objects into the forge (add only) ----
# Plain file copies, no git process writes: a pack is named by its own hash, so a name already in
# the forge is the same pack and is skipped, and so is any loose object already there. Each .pack
# lands before its .idx (git finds a pack only by its .idx). New files inherit the folder's ACL.
$fp = Join-Path $Forge 'objects\pack'
$mp = Join-Path $Mirror 'objects\pack'
$nPack = 0; $nLoose = 0; $bytes = [int64]0
foreach ($idx in @(Get-ChildItem -LiteralPath $mp -Filter 'pack-*.idx')) {
    $pk = [IO.Path]::ChangeExtension($idx.FullName, '.pack')
    if (-not (Test-Path -LiteralPath $pk)) { Stop-Here "mirror.git pack $($idx.Name) has no .pack" }
    $dIdx = Join-Path $fp $idx.Name
    $dPk = Join-Path $fp ([IO.Path]::GetFileName($pk))
    if (Test-Path -LiteralPath $dIdx) { continue }
    Copy-Item -LiteralPath $pk -Destination "$dPk.part" -Force
    if ((Get-Sha "$dPk.part") -ne (Get-Sha $pk)) { Stop-Here "copy of $pk did not match" }
    Move-Item -LiteralPath "$dPk.part" -Destination $dPk -Force
    Copy-Item -LiteralPath $idx.FullName -Destination "$dIdx.part" -Force
    Move-Item -LiteralPath "$dIdx.part" -Destination $dIdx -Force
    $nPack++; $bytes += (Get-Item -LiteralPath $dPk).Length
}
foreach ($dir in @(Get-ChildItem -LiteralPath (Join-Path $Mirror 'objects') -Directory | Where-Object { $_.Name -match '^[0-9a-f]{2}$' })) {
    foreach ($o in @(Get-ChildItem -LiteralPath $dir.FullName -File | Where-Object { $_.Name -match '^[0-9a-f]{38}$' })) {
        $dd = Join-Path $Forge "objects\$($dir.Name)"
        $do = Join-Path $dd $o.Name
        if (Test-Path -LiteralPath $do) { continue }
        if (-not (Test-Path -LiteralPath $dd)) { $null = New-Item -ItemType Directory -Path $dd }
        Copy-Item -LiteralPath $o.FullName -Destination "$do.part" -Force
        Move-Item -LiteralPath "$do.part" -Destination $do -Force
        $nLoose++
    }
}
Say ('A done: copied {0} pack(s) ({1:N0} bytes) and {2} loose object(s) from mirror.git into the forge; nothing in the forge was deleted or rewritten' -f $nPack, $bytes, $nLoose)

# ---- B. verify ----
if (-not (Test-Obj $Forge $LiveHead)) { Stop-Here "post-check: the forge still cannot read $LiveHead" }
$rl = Git-Out $Forge "rev-list --count $LiveHead"
$n = "$($rl.out | Select-Object -Last 1)".Trim()
if ($rl.rc -ne 0 -or $n -notmatch '^\d+$') { Stop-Here "post-check: the forge cannot walk the live branch from $LiveHead (rc $($rl.rc))" }
$ff = Git-Out $Forge 'fsck --connectivity-only --no-dangling --no-progress'
$lines = @($ff.out | Where-Object { $_ })
$bad = @($lines | Where-Object { $_ -match 'missing|broken link|invalid sha1 pointer|bad object|not a valid' -and $_ -notmatch $KnownMissing })
foreach ($w in @($lines | Where-Object { $bad -notcontains $_ } | Select-Object -First 20)) { Say "B note (not a reachability problem): $w" }
if ($bad.Count -gt 0) { Stop-Here "post-check: forge fsck still reports $($bad.Count) unreachable-object lines, e.g. $($bad | Select-Object -First 3)" }
Say "B done: the forge reads $LiveHead and walks $n commits; fsck --connectivity-only reports no missing object beyond the known old tag ($($lines.Count) line(s) in all)"

# ---- C. re-queue the LIVE merge packet (the refused copy stays) ----
foreach ($f in $Pins.Keys) {
    $src = Join-Path $Inbox "refused\$f"
    if (-not (Test-Path -LiteralPath $src)) { Stop-Here "no $src" }
    if ((Get-Sha $src) -ne $Pins[$f]) { Stop-Here "$src is not the pinned bytes" }
}
foreach ($f in @('live-merge-r25.bundle', 'live-merge-r25.json')) {   # bundle first, then its manifest
    $dst = Join-Path $Inbox $f
    $part = "$dst.part"
    [IO.File]::WriteAllBytes($part, [IO.File]::ReadAllBytes((Join-Path $Inbox "refused\$f")))
    Move-Item -LiteralPath $part -Destination $dst -Force
    if ((Get-Sha $dst) -ne $Pins[$f]) { Stop-Here "post-check: $dst is not the pinned bytes" }
}
Say "C done: the LIVE merge packet is back in $Inbox (pinned bytes); the refused copy is kept; the next loop pass imports it and Audit's waiting verdict posts"

Say 'DONE: the forge reads its own history again and the LIVE merge is queued; the box takes it on its next pass'
'ALL DONE - nothing more is needed from you'
