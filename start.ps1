# NEW TRADING SERVER, the one paste. Opens an encrypted door that only the old server's key can use, then waits:
# everything else arrives through that door and installs itself. Holds no password, no secret and no address.
$ErrorActionPreference = 'Stop'
if (Test-Path 'C:\ProgramData\QuantBox\scratch') { throw 'This is the OLD server. Paste it on the new one.' }
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrators')) { throw 'Open PowerShell with right-click, Run as administrator.' }
if ($old -notmatch '^\d{1,3}(\.\d{1,3}){3}$') { throw 'The first part of the paste is missing.' }
Set-ExecutionPolicy -Scope Process Bypass -Force
$m = 'C:\migration'; New-Item -ItemType Directory -Force $m | Out-Null
Set-Content "$m\old_box.pub" 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFvwCLib59VXXZ4dhQcs1rworjThUhrNSD56cQD3sNMK quant-link' -Encoding ascii
Set-Content "$m\Setup-Link.ps1" @'
# NEW BOX, elevated, first of all: one sftp-only user in one folder, reachable only from the old box. It is enough on
# its own for the critical backup to start; the trading desk is installed later by Bootstrap-WindowsExec.ps1.
param([Parameter(Mandatory)][string]$OldBoxIp, [Parameter(Mandatory)][string]$OldBoxKey)
$ErrorActionPreference = 'Stop'
if (Test-Path 'C:\ProgramData\QuantBox\scratch') { throw 'this is the OLD trading box; refusing' }
$link = 'C:\ProgramData\quant-link'
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0 | Out-Null
$jail = "$link\chroot"; foreach ($s in 'book', 'slices', 'exec_state', 'exec_logs', 'market', 'handover') { New-Item -ItemType Directory -Force "$jail\spool\$s" | Out-Null }
New-Item -ItemType Directory -Force "$jail\backup" | Out-Null
if (-not (Get-LocalUser link -EA SilentlyContinue)) {
    $b = [byte[]]::new(24); [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
    New-LocalUser link -Password (ConvertTo-SecureString ('Aa1!' + [Convert]::ToBase64String($b)) -AsPlainText -Force) -PasswordNeverExpires -UserMayNotChangePassword | Out-Null }
Add-LocalGroupMember -Group Users -Member link -EA SilentlyContinue
# ProgramData lets every ordinary user create files in any folder below it, and read them (link.key lives here too)
icacls $link /inheritance:r /grant '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' | Out-Null; if ($LASTEXITCODE) { throw 'icacls quant-link' }
icacls $jail /grant 'link:(RX)' | Out-Null; foreach ($d in 'spool', 'backup') { icacls "$jail\$d" /grant 'link:(OI)(CI)M' | Out-Null; if ($LASTEXITCODE) { throw "icacls $d" } }
$keys = "$env:ProgramData\ssh\link_keys"; Set-Content $keys (Get-Content $OldBoxKey -Raw) -Encoding ascii
icacls $keys /setowner Administrators | Out-Null        # sshd ignores a key file owned by an ordinary account
icacls $keys /inheritance:r /grant 'SYSTEM:F' 'Administrators:F' | Out-Null
Start-Service sshd; Stop-Service sshd                       # the first start writes the default config
$conf = "$env:ProgramData\ssh\sshd_config"
if (-not (Select-String -Path $conf -Pattern 'quant-link' -Quiet)) {
    # Server 2025 ships an AllowGroups line that shuts this user out; AllowUsers below is the stricter rule
    $t = (Get-Content $conf -Raw) -replace '(?m)^\s*AllowGroups', '#AllowGroups'
    $head = "# quant-link`nPasswordAuthentication no`nKbdInteractiveAuthentication no`nAllowUsers link`n"
    $tail = "`nMatch User link`n    AuthorizedKeysFile __PROGRAMDATA__/ssh/link_keys`n    ChrootDirectory $($jail -replace '\\', '/')`n    ForceCommand internal-sftp`n    AllowTcpForwarding no`n    PermitTTY no`n"
    Set-Content $conf ($head + $t + $tail) -Encoding ascii }
Set-Service sshd -StartupType Automatic; Start-Service sshd
Get-NetFirewallRule -Name '*OpenSSH*' -EA SilentlyContinue | Disable-NetFirewallRule
New-NetFirewallRule -Name quant-link-ssh -DisplayName 'quant link (old box only)' -Direction Inbound -Protocol TCP -LocalPort 22 -RemoteAddress $OldBoxIp -Action Allow -EA SilentlyContinue | Out-Null
"READY. {0} GB free. Host key:" -f [math]::Round((Get-PSDrive C).Free / 1GB)
Get-Content "$env:ProgramData\ssh\ssh_host_ed25519_key.pub"
'@ -Encoding ascii
Write-Host 'Opening the door (about 2 minutes)...'
& "$m\Setup-Link.ps1" -OldBoxIp $old -OldBoxKey "$m\old_box.pub" | Out-Null
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notmatch '^(127|169\.254|10|192\.168|172\.(1[6-9]|2\d|3[01]))\.' } | Select-Object -First 1).IPAddress
if (-not $ip) { $ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object IPAddress -ne '127.0.0.1' | Select-Object -First 1).IPAddress }
$hk = (Get-Content "$env:ProgramData\ssh\ssh_host_ed25519_key.pub").Split(' ')[0, 1] -join ' '
Write-Host "`nCOPY THIS LINE TO CLAUDE:`n" -ForegroundColor Green; Write-Host "NEWBOX $ip $hk`n"
Write-Host 'Leave this window open. The rest installs itself here.'
$h = 'C:\ProgramData\quant-link\chroot\spool\handover'
while (-not (Test-Path "$h\kit.zip")) { Start-Sleep 3 }
Write-Host 'The desk has arrived. Installing (about 20 minutes)...'
Remove-Item "$m\kit" -Recurse -Force -EA SilentlyContinue
Expand-Archive "$h\kit.zip" "$m\kit" -Force
& "$m\kit\scripts\Finish-NewBox.ps1" -OldBoxIp $old
