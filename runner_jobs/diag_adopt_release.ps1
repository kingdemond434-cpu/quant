# diag_adopt_release.ps1 - READ-ONLY: why MT5-AdoptRelease exits 2 (0x80070002) in ~1 s every run.
# The task runs (SYSTEM): powershell -File C:\ProgramData\QuantBox\guard\adopt\tree\desks\mt5\scripts\Adopt-And-Seal.ps1
#   -RepoRoot C:\opt\quant -GuardRoot C:\ProgramData\QuantBox\guard\adopt\tree -Pinned
# Medium can't read the guard tree. Candidates: the -File path is missing (powershell exits 2), or the
# script's "no python interpreter found" exit 2. This job only LOOKS: existence, hashes, the
# interpreter-search lines, the guard-tree log tail, and which interpreters SYSTEM can see.
# It runs nothing from the guard tree and changes nothing. No secrets are read.
$ErrorActionPreference = 'Continue'
$G = 'C:\ProgramData\QuantBox\guard\adopt\tree'
$S = Join-Path $G 'desks\mt5\scripts\Adopt-And-Seal.ps1'
"== guard tree =="
foreach ($p in @('C:\ProgramData\QuantBox\guard', 'C:\ProgramData\QuantBox\guard\adopt', $G, (Join-Path $G 'desks\mt5\scripts'), $S)) {
    $e = Test-Path -LiteralPath $p
    $extra = ''
    if ($e -and (Test-Path -LiteralPath $p -PathType Leaf)) { $i = Get-Item -LiteralPath $p; $extra = " len=$($i.Length) mtime=$($i.LastWriteTimeUtc.ToString('s'))Z sha256=$((Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower())" }
    "EXISTS=$e $p$extra"
}
if (Test-Path -LiteralPath 'C:\ProgramData\QuantBox\guard\adopt') {
    "== guard\adopt listing (2 levels) =="
    Get-ChildItem -LiteralPath 'C:\ProgramData\QuantBox\guard\adopt' -Force -ErrorAction SilentlyContinue | ForEach-Object { "  $($_.Mode) $($_.LastWriteTimeUtc.ToString('s'))Z $($_.Name)" }
    if (Test-Path -LiteralPath $G) { Get-ChildItem -LiteralPath $G -Force -ErrorAction SilentlyContinue | Select-Object -First 40 | ForEach-Object { "    $($_.Mode) $($_.Name)" } }
}
if (Test-Path -LiteralPath $S) {
    "== interpreter search in the guard copy (lines mentioning python/venv/py/exit) =="
    Select-String -LiteralPath $S -Pattern 'python|\.venv|\bpy\b|exit\s+\d|param\(|Pinned|GuardRoot|RepoRoot' | Select-Object -First 60 | ForEach-Object { "  {0,4}: {1}" -f $_.LineNumber, $_.Line.TrimEnd() }
    $log = Join-Path $G 'desks\mt5\logs\adopt_and_seal.log'
    "== guard-tree log: $log =="
    if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Tail 40 } else { "  (absent)" }
}
"== interpreters visible to SYSTEM =="
foreach ($p in @('C:\opt\quant\.venv\Scripts\python.exe', (Join-Path $G '.venv\Scripts\python.exe'), 'C:\Program Files\Python314\python.exe', 'C:\Windows\py.exe')) { "EXISTS=$(Test-Path -LiteralPath $p) $p" }
foreach ($n in @('py', 'python', 'python3')) { $c = Get-Command $n -ErrorAction SilentlyContinue; "Get-Command $n -> $(if ($c) { $c.Source } else { 'none' })" }
"SYSTEM PATH entries:"; ($env:PATH -split ';') | Where-Object { $_ } | ForEach-Object { "  $_" }
"== task definition (for the record) =="
$t = Get-ScheduledTask -TaskName 'MT5-AdoptRelease' -ErrorAction SilentlyContinue
if ($t) { $t.Actions | ForEach-Object { "  exec=$($_.Execute) args=$($_.Arguments) wd=$($_.WorkingDirectory)" }; "  user=$($t.Principal.UserId) runlevel=$($t.Principal.RunLevel) state=$($t.State)" }
"DIAG_ADOPT DONE"
exit 0
