# diag_adopt_release2.ps1 - READ-ONLY, step 2: print the guard copy's -Pinned preamble (lines 90-160),
# python.txt, and the Test-GitAclSealed function text, so the fix is written against the real code.
# Executes nothing from the guard tree; only Get-Content / Select-String / Test-Path / Get-FileHash.
$ErrorActionPreference = 'Continue'
$A = 'C:\ProgramData\QuantBox\guard\adopt'
$S = Join-Path $A 'tree\desks\mt5\scripts\Adopt-And-Seal.ps1'
$Acl = Join-Path $A 'tree\ops\box_git\runas\git_acl.ps1'
"== $S lines 1-40 (param block) and 85-165 =="
$L = Get-Content -LiteralPath $S
for ($i = 0; $i -lt [Math]::Min(40, $L.Count); $i++) { "{0,4}: {1}" -f ($i + 1), $L[$i] }
"  ..."
for ($i = 84; $i -lt [Math]::Min(165, $L.Count); $i++) { "{0,4}: {1}" -f ($i + 1), $L[$i] }
"== $A\python.txt =="
$pt = Join-Path $A 'python.txt'
if (Test-Path -LiteralPath $pt) { Get-Content -LiteralPath $pt | ForEach-Object { "  $_"; $p = $_.Trim(); if ($p) { "  Test-Path=$(Test-Path -LiteralPath $p)" } } }
"== $A\old_action.json =="
$oa = Join-Path $A 'old_action.json'; if (Test-Path -LiteralPath $oa) { Get-Content -LiteralPath $oa }
"== venv layout =="
foreach ($p in @("$A\venv\pyvenv.cfg", "$A\venv\Scripts\python.exe", "$A\venv\Lib\site-packages\sitecustomize.py")) { "EXISTS=$(Test-Path -LiteralPath $p) $p" }
if (Test-Path -LiteralPath "$A\venv\pyvenv.cfg") { Get-Content -LiteralPath "$A\venv\pyvenv.cfg" | ForEach-Object { "  $_" } }
Get-ChildItem -LiteralPath "$A\venv" -Recurse -Filter '*.pth' -ErrorAction SilentlyContinue | ForEach-Object { "  PTH $($_.FullName): $((Get-Content -LiteralPath $_.FullName) -join ' | ')" }
Get-ChildItem -LiteralPath "$A\venv" -Recurse -Filter 'sitecustomize.py' -ErrorAction SilentlyContinue | ForEach-Object { "  SITECUSTOMIZE $($_.FullName) sha256=$((Get-FileHash -LiteralPath $_.FullName).Hash.ToLower())" }
"== $Acl : Test-GitAclSealed and helpers =="
if (Test-Path -LiteralPath $Acl) {
    $T = Get-Content -LiteralPath $Acl
    "  len=$($T.Count) lines sha256=$((Get-FileHash -LiteralPath $Acl).Hash.ToLower())"
    for ($i = 0; $i -lt $T.Count; $i++) { "{0,4}: {1}" -f ($i + 1), $T[$i] }
} else { "  (absent)" }
"DIAG_ADOPT2 DONE"
exit 0
