# restart_fusion_terminal.ps1 -- runner job (SYSTEM). Clears the hung Fusion MT5 terminal(s) so MT5-TerminalBoot
# relaunches ONE Fusion terminal in the interactive session. Since 2026-12-02 16:46Z every e8_gold / AccountState /
# ContractTerms attach fails (-10004 No IPC) and TerminalBoot refuses ("Fusion terminals span sessions").
# Touches ONLY terminal64 processes whose Path equals the Fusion exe. Never touches the FTMO terminal or any order,
# position or file. Terminating a terminal does not close server-side positions.
# Exit: 0 OK relaunch confirmed | 3 STOP a terminal64 path unreadable (nothing killed) | 4 STOP kill not confirmed
#       5 killed OK but relaunch not confirmed within 120 s (TerminalBoot runs every ~10 min and will retry)
$ErrorActionPreference = 'Stop'
$exe  = 'C:\Program Files\Fusion Markets MetaTrader 5\terminal64.exe'
$ok   = 'C:\opt\quant\desks\mt5\data\terminal_boot_ok.json'
$t0   = (Get-Date).ToUniversalTime()
function Say([string]$m) { Write-Output ("{0} {1}" -f (Get-Date).ToUniversalTime().ToString('HH:mm:ssZ'), $m) }

$all = @(Get-Process -Name terminal64 -ErrorAction SilentlyContinue)
$fus = @()
foreach ($p in $all) {
    $path = $null
    try { $path = $p.Path } catch { $path = $null }
    if (-not $path) { Say ("STOP: terminal64 pid {0} session {1} path unreadable; nothing killed" -f $p.Id, $p.SessionId); exit 3 }
    $resp = $null; try { $resp = $p.Responding } catch { }
    Say ("seen pid {0} session {1} responding {2} fusion {3}" -f $p.Id, $p.SessionId, $resp, ($path -ieq $exe))
    if ($path -ieq $exe) { $fus += $p }
}
Say ("fusion terminals: {0} of {1}" -f $fus.Count, $all.Count)

foreach ($p in $fus) {
    try { Stop-Process -Id $p.Id -Force -ErrorAction Stop; Say ("stopped pid {0} session {1}" -f $p.Id, $p.SessionId) }
    catch { Say ("stop pid {0} raised: {1}" -f $p.Id, $_.Exception.Message) }
}
Start-Sleep -Seconds 10
foreach ($p in $fus) {
    if (Get-Process -Id $p.Id -ErrorAction SilentlyContinue) { Say ("STOP: pid {0} still running after kill" -f $p.Id); exit 4 }
}

try { Start-ScheduledTask -TaskName 'MT5-TerminalBoot'; Say 'started MT5-TerminalBoot' }
catch { Say ("Start-ScheduledTask MT5-TerminalBoot raised: {0}" -f $_.Exception.Message) }

$deadline = (Get-Date).AddSeconds(120)
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 10
    $new = @(Get-Process -Name terminal64 -ErrorAction SilentlyContinue | Where-Object { try { $_.Path -ieq $exe } catch { $false } })
    $okNew = $false
    if (Test-Path -LiteralPath $ok) { $okNew = ((Get-Item -LiteralPath $ok).LastWriteTimeUtc -gt $t0) }
    if ($new.Count -eq 1 -and $okNew) {
        Say ("OK relaunched pid {0} session {1}; terminal_boot_ok.json fresh" -f $new[0].Id, $new[0].SessionId); exit 0
    }
}
$new = @(Get-Process -Name terminal64 -ErrorAction SilentlyContinue | Where-Object { try { $_.Path -ieq $exe } catch { $false } })
Say ("relaunch NOT confirmed in 120 s: fusion terminals now {0}" -f $new.Count)
exit 5
