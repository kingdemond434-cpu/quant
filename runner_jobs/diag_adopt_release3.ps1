# diag_adopt_release3.ps1 - READ-ONLY, step 3: replay ONLY the two -Pinned pre-checks of the guard's
# Adopt-And-Seal.ps1 (lines 98-126) exactly as the task does (SYSTEM, cwd C:\opt\quant, same env), and
# print what each returns - this time WITH the probe's stderr, which line 110 discards.
# (A) the isolation probe: the pinned python prints [safe_path and _quant_pinned_fence] + sys.path.
# (B) Test-GitAclSealed -RepoRoot C:\opt\quant (dot-sourced from the guard tree: a pure ACL reader).
# No adoption, no git call, no write anywhere except this job's own stdout.
$ErrorActionPreference = 'Continue'
$RepoRoot  = 'C:\opt\quant'
$GuardRoot = 'C:\ProgramData\QuantBox\guard\adopt\tree'
Set-Location -LiteralPath $RepoRoot
$pinPy = Join-Path (Split-Path -Parent $GuardRoot) 'python.txt'
$py = (Get-Content -LiteralPath $pinPy -TotalCount 1).Trim()
"python.txt -> $py exists=$(Test-Path -LiteralPath $py)"
$env:QUANT_ADOPT_PINNED = '1'; $env:PYTHONPATH = $GuardRoot; $env:PYTHONSAFEPATH = '1'; $env:PYTHONNOUSERSITE = '1'
Remove-Item Env:PYTHONHOME, Env:PYTHONSTARTUP -ErrorAction SilentlyContinue
$env:QUANT_LEDGER_ROOT = $RepoRoot; $env:QUANT_PINNED_PYTHON = $py; $env:QUANT_GUARD_ROOT = $GuardRoot
"== (A) probe stdout (line 110's exact -c) =="
$code = "import sys, json; print(json.dumps([bool(getattr(sys.flags, 'safe_path', False)) and bool(getattr(sys, '_quant_pinned_fence', False))] + sys.path))"
$probe = (@(& $py -c $code 2>$null) -join '')
"  rc=$LASTEXITCODE probe=$probe"
"== (A) the same probe, stderr shown =="
$tmpE = [IO.Path]::GetTempFileName()
$p = Start-Process -FilePath $py -ArgumentList @('-c', "`"$code`"") -NoNewWindow -Wait -PassThru -RedirectStandardError $tmpE -RedirectStandardOutput ([IO.Path]::GetTempFileName())
"  rc=$($p.ExitCode)"; Get-Content -LiteralPath $tmpE | Select-Object -First 40 | ForEach-Object { "  ERR $_" }
Remove-Item -LiteralPath $tmpE -Force -ErrorAction SilentlyContinue
"== (A) pieces =="
& $py -c "import sys; print('safe_path', getattr(sys.flags,'safe_path',None)); print('fence', getattr(sys,'_quant_pinned_fence',None)); print('prefix', sys.prefix); print('base', sys.base_prefix); import site; print('sitepkgs', site.getsitepackages()); print('ENABLE_USER_SITE', site.ENABLE_USER_SITE)" 2>&1 | ForEach-Object { "  $_" }
& $py -c "import sitecustomize; print('sitecustomize file', sitecustomize.__file__)" 2>&1 | ForEach-Object { "  $_" }
$sp = @(); try { $sp = @(ConvertFrom-Json -InputObject $probe) } catch { "  (probe is not JSON)" }
$rootLow = $RepoRoot.TrimEnd('\').ToLowerInvariant() + '\'
$leak = @($sp | Select-Object -Skip 1 | Where-Object { "$_" -eq '' -or ("$_".TrimEnd('\') + '\').ToLowerInvariant().StartsWith($rootLow) })
"  verdict: count=$($sp.Count) flag=$(if ($sp.Count) { $sp[0] } else { '-' }) leaks=$($leak -join ' | ')"
"== (B) Test-GitAclSealed =="
. (Join-Path $GuardRoot 'ops\box_git\runas\git_acl.ps1')
$unsealed = @(Test-GitAclSealed -RepoRoot $RepoRoot)
"  unsealed_count=$($unsealed.Count)"; $unsealed | ForEach-Object { "  REASON $_" }
"DIAG_ADOPT3 DONE"
exit 0
