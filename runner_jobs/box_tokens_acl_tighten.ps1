# box_tokens_acl_tighten.ps1 - remove the one explicit `Administrator` (the local USER, not the
# Administrators group) allow-ACE from C:\ProgramData\QuantBox\forge\box-tokens.
# Found 2026-12-02 (RC, read-only): the dir carries VMI3571445\Administrator:(OI)(CI)(RX), which the
# installer (install_box_forge.ps1:471 grants quantgate only) never set, so any UN-elevated process
# running as Administrator can read merge-gate.token and auditor.token. BUILTIN\Administrators:(F)
# stays, so elevated admin keeps full access. No other ACE is touched; no token file is opened.
# Audit (2026-12-02 06:51Z): tightening, not C9. Pre-check, icacls before/after, read-back.
# Run as SYSTEM by QuantGuard-Runner, exact sha, no edits.
$ErrorActionPreference = 'Stop'
$Dir = 'C:\ProgramData\QuantBox\forge\box-tokens'
function Stop-Here([string]$m) { Write-Output "ACL_TIGHTEN STOP: $m"; exit 1 }
$id = [Security.Principal.WindowsIdentity]::GetCurrent()
if (-not (New-Object Security.Principal.WindowsPrincipal($id)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Here 'not elevated' }
if (-not (Test-Path -LiteralPath $Dir -PathType Container)) { Stop-Here "missing: $Dir" }
$AdminUser = New-Object Security.Principal.NTAccount("$env:COMPUTERNAME", 'Administrator')
$AdminSid  = $AdminUser.Translate([Security.Principal.SecurityIdentifier]).Value
# Measured 2026-12-02 (whoami /user): on this Cloudbase-Init image the account NAMED Administrator is an
# ordinary local user, RID 1001; the built-in RID-500 is renamed cloudbase-admin and disabled. Pin the SID.
$PinnedSid = 'S-1-5-21-3458943679-340620775-2030397264-1001'
if ($AdminSid -ne $PinnedSid) { Stop-Here "local Administrator SID is not the pinned RID-1001 account: $AdminSid" }

# ---- 1. pre-check: who reads box-tokens. Every task and service whose action/script mentions it.
Write-Output '== PRE-CHECK: tasks and services that reference box-tokens or a forge token file =='
$pat = 'box-tokens|\.token\b|loop\.json'
$risk = @()
foreach ($t in Get-ScheduledTask) {
    $u = [string]$t.Principal.UserId; $lvl = [string]$t.Principal.RunLevel
    foreach ($a in $t.Actions) {
        $txt = "$($a.Execute) $($a.Arguments) $($a.WorkingDirectory)"
        $hit = $txt -match $pat
        # follow one level into a script file named in the arguments
        foreach ($m in [regex]::Matches($txt, '[A-Za-z]:\\[^"''\s]+\.(ps1|py|cmd|bat)')) {
            $f = $m.Value
            if ((Test-Path -LiteralPath $f -PathType Leaf) -and ((Get-Item -LiteralPath $f).Length -lt 5MB)) {
                if (Select-String -LiteralPath $f -Pattern $pat -Quiet) { $hit = $true }
            }
        }
        if ($hit) {
            Write-Output ("TASK {0}{1} user={2} runlevel={3} exec={4}" -f $t.TaskPath, $t.TaskName, $u, $lvl, $a.Execute)
            if ($u -match '(^|\\)Administrator$' -and $lvl -ne 'Highest') { $risk += "$($t.TaskPath)$($t.TaskName)" }
        }
    }
}
foreach ($s in Get-CimInstance Win32_Service -ErrorAction SilentlyContinue) {
    if ("$($s.PathName)" -match $pat -or "$($s.Name)" -match 'Quant') {
        Write-Output ("SERVICE {0} account={1} state={2}" -f $s.Name, $s.StartName, $s.State)
        if ("$($s.StartName)" -match '(^|\\)Administrator$') { $risk += "service $($s.Name)" }
    }
}
if ($risk.Count) { Stop-Here ("un-elevated Administrator readers found, nothing changed: " + ($risk -join '; ')) }
Write-Output 'PRE-CHECK OK: no un-elevated Administrator task or service reads box-tokens'

# ---- 2. icacls before
Write-Output '== ICACLS BEFORE =='
& icacls.exe $Dir | Write-Output
Get-ChildItem -LiteralPath $Dir -Force | ForEach-Object { & icacls.exe $_.FullName | Write-Output }

$acl = Get-Acl -LiteralPath $Dir
$mine = @($acl.Access | Where-Object { -not $_.IsInherited -and $_.AccessControlType -eq 'Allow' -and
          ($_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $AdminSid) })
if ($mine.Count -eq 0) { Write-Output 'NOTHING TO DO: no explicit Administrator allow-ACE on the dir'; exit 0 }
$others = @($acl.Access | Where-Object { -not ($_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $AdminSid) })
$othersBefore = ($others | ForEach-Object { "$($_.IdentityReference)|$($_.FileSystemRights)|$($_.AccessControlType)|$($_.IsInherited)|$($_.InheritanceFlags)" }) -join "`n"

# ---- 3. remove ONLY the explicit Administrator-user allow ACEs on the dir (children inherit the change)
foreach ($r in $mine) { $null = $acl.RemoveAccessRuleSpecific($r) }
Set-Acl -LiteralPath $Dir -AclObject $acl
Write-Output "REMOVED $($mine.Count) explicit allow ACE(s) for $env:COMPUTERNAME\Administrator ($AdminSid)"

# ---- 4. icacls after + read-back
Write-Output '== ICACLS AFTER =='
& icacls.exe $Dir | Write-Output
Get-ChildItem -LiteralPath $Dir -Force | ForEach-Object { & icacls.exe $_.FullName | Write-Output }
$acl2 = Get-Acl -LiteralPath $Dir
$othersAfter = (@($acl2.Access | Where-Object { -not ($_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $AdminSid) }) |
    ForEach-Object { "$($_.IdentityReference)|$($_.FileSystemRights)|$($_.AccessControlType)|$($_.IsInherited)|$($_.InheritanceFlags)" }) -join "`n"
if ($othersAfter -ne $othersBefore) { Stop-Here 'another ACE changed - report to Audit (no retry)' }
$left = @(Get-ChildItem -LiteralPath $Dir -Force | ForEach-Object { (Get-Acl -LiteralPath $_.FullName).Access } |
          Where-Object { $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $AdminSid })
$left += @($acl2.Access | Where-Object { $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $AdminSid })
if ($left.Count) { Stop-Here "an Administrator-user ACE remains ($($left.Count)) - likely an explicit ACE on a file; report to Audit" }
$need = @{ 'quantgate' = 'Read'; 'SYSTEM' = 'FullControl' }
foreach ($k in $need.Keys) {
    $ok = @($acl2.Access | Where-Object { "$($_.IdentityReference)" -match "\\$k$" -and $_.AccessControlType -eq 'Allow' -and
             (($_.FileSystemRights -band [Security.AccessControl.FileSystemRights]::$($need[$k])) -eq [Security.AccessControl.FileSystemRights]::$($need[$k])) })
    if (-not $ok.Count) { Stop-Here "$k lost its $($need[$k]) - report to Audit" }
    Write-Output "READBACK $k keeps $($need[$k])"
}
Write-Output 'READBACK Administrator-user: no ACE on dir or files (un-elevated listing should now be denied; the RC session checks that by listing the dir, never opening a file)'
Write-Output 'ACL_TIGHTEN DONE'
exit 0
