<#
.SYNOPSIS
    The box's last line of self-recovery: restart what is dead, reboot only as a last resort,
    and tell the outside rescuer it is alive.

.DESCRIPTION
    WHY (zuck 2026-12-29 15:38Z: "It goes offline I want a thing where it doesn't rely on it n can
    reboot itself"). On 12-24 the box stopped publishing (live branch, dashboard) and on 12-29 the
    box Claude session went silent. Nothing on the box escalates past "restart one task": every
    existing watchdog heals a single organ (stall_watch sheds memory, bridge_watchdog restarts the
    Claude bridge, reboot_drill re-enables tasks), and each of them needs the scheduler, CIM or
    Python to be healthy. When the box as a whole wedges, a person had to notice and reboot it.

    THIS SCRIPT (task Quant-BoxRecover, SYSTEM, at startup and every 5 minutes) is deliberately
    small and uses NO CIM (it has hung on this box), NO Python and NO network except one beat:
        1. MEASURES  memory (commit and physical, GlobalMemoryStatusEx), C: free space, uptime,
                     whether an interactive desktop exists (explorer.exe in a session > 0), how
                     many MT5 terminals run, the age of each heartbeat file in box_recover.json,
                     and how long ago each watched task last ran (schtasks.exe, not CIM).
        2. KICKS     the owning task of anything stale (schtasks /Run; /End first only for a task
                     that stopped firing), at most once per kick_gap_min and kicks_per_day per task.
                     It reuses the tasks that already exist (MT5-StallWatch, MT5-GatewayResident,
                     MT5-TerminalBoot, Claude-Bridge-Watchdog, Claude-KeepAlive, ...); it adds no
                     second copy of any of them.
        3. REBOOTS   only when one of these held for several passes in a row AND the box has been
                     up at least boot_grace_min AND the reboot budget allows it:
                        MEMORY   commit or physical memory below the floor (stall_watch's shedding
                                 has had its chance), mem_strikes passes
                        DESKTOP  auto-logon is on but no desktop exists: MT5 cannot run, and only a
                                 reboot logs the desktop back in, desktop_strikes passes
                        WEDGED   every critical heartbeat stale after its task was kicked,
                                 wedged_strikes passes
                     Budget: min_reboot_gap_h between reboots, max_reboots_7d per rolling week. A
                     spent budget is reported (REBOOT_DEFERRED_BUDGET), never overridden.
                     A reboot is graceful (shutdown /r /t 120). Open positions stay at the broker
                     with their own stops; the gateway's RESTART RECONCILE (order_door.py) restores
                     a stop on any position found without one when it comes back.
        4. BEATS     POSTs a one-line health summary to the off-box rescuer (ops/box_rescue_worker)
                     when C:\ProgramData\QuantBox\recover\rescue.json exists. The rescuer reboots the
                     server through the Contabo API when the beats STOP (the box is too dead to run
                     this script at all).

    PAUSE: create C:\ProgramData\QuantBox\RECOVER_HOLD (kicks and beats continue, reboots stop).
    OUTPUT: C:\ProgramData\QuantBox\recover\status.json (every pass), ledger.jsonl (every action).

    -DryRun measures and decides but kicks, reboots and beats nothing. -NoMain only defines the
    functions (the tests dot-source it that way).
#>
[CmdletBinding()]
param(
    [string] $Config = (Join-Path $PSScriptRoot "box_recover.json"),
    [string] $Root = "C:\ProgramData\QuantBox",
    [switch] $DryRun,
    [switch] $NoMain
)
$ErrorActionPreference = "Continue"

$Defaults = @{
    desk_root = "C:\opt\quant"; boot_grace_min = 45; kick_gap_min = 20; kicks_per_day = 6
    commit_free_min_pct = 3.0; phys_free_min_mb = 1024; disk_free_min_gb = 5.0
    mem_strikes = 3; desktop_strikes = 3; wedged_strikes = 6
    min_reboot_gap_h = 6; max_reboots_7d = 3; terminals_min = 0; terminal_kick = @()
    beats = @(); tasks = @()
}

function Get-Cfg([string] $path) {
    $cfg = @{}
    foreach ($k in $Defaults.Keys) { $cfg[$k] = $Defaults[$k] }
    try {
        $j = Get-Content -LiteralPath $path -Raw -ErrorAction Stop | ConvertFrom-Json
        foreach ($p in $j.PSObject.Properties) { $cfg[$p.Name] = $p.Value }
    } catch { }
    return $cfg
}

# The FX week, conservatively: Sunday 22:00 UTC to Friday 21:00 UTC.
function Test-MarketOpen([datetime] $utc) {
    $d = $utc.DayOfWeek; $h = $utc.Hour
    if ($d -eq [DayOfWeek]::Saturday) { return $false }
    if ($d -eq [DayOfWeek]::Sunday) { return ($h -ge 22) }
    if ($d -eq [DayOfWeek]::Friday) { return ($h -lt 21) }
    return $true
}

function Get-RecentTimes($list, [datetime] $now, [double] $hours) {
    $out = @()
    foreach ($t in @($list)) {
        if (-not $t) { continue }
        try { $dt = [datetime]::Parse([string]$t, [Globalization.CultureInfo]::InvariantCulture,
                                     [Globalization.DateTimeStyles]::RoundtripKind).ToUniversalTime() } catch { continue }
        if (($now - $dt).TotalHours -le $hours) { $out += $dt.ToString("o") }
    }
    return ,$out
}

# PURE: observations + previous state -> what to do. No I/O, so it is tested off the box.
#   A beat whose kick task carries desks\mt5\data\TASK_HOLD_<task> (the reboot drill's convention
#   for "disabled on purpose") is skipped: a deliberate stop never counts toward WEDGED.
#   $obs: uptime_min, autologon, desktop, terminals, commit_free_pct, phys_free_mb, disk_free_gb,
#         market_open, hold, beats=@(@{name;age_min;max_age_min;critical;market_only;kick}),
#         tasks=@(@{name;since_run_min;max_since_run_min})
#   returns @{ verdict; reasons; kicks=@(@{task;end}); reboot; reboot_reason; state }
function Get-RecoverDecision([hashtable] $obs, [hashtable] $state, [hashtable] $cfg, [datetime] $now) {
    $st = @{ mem = 0; desktop = 0; wedged = 0; kicks = @{}; reboots = @() }
    if ($state) { foreach ($k in $state.Keys) { $st[$k] = $state[$k] } }
    if (-not ($st.kicks -is [hashtable])) {
        $h = @{}; if ($st.kicks) { foreach ($p in $st.kicks.PSObject.Properties) { $h[$p.Name] = @($p.Value) } }
        $st.kicks = $h
    }
    $st.reboots = Get-RecentTimes $st.reboots $now (24 * 7)
    $reasons = @(); $kicks = @(); $kickTasks = @{}

    function Want-Kick([string] $task, [bool] $end) {
        if (-not $task -or $kickTasks.ContainsKey($task)) { return }
        $recent = Get-RecentTimes $st.kicks[$task] $now 24
        $st.kicks[$task] = $recent
        $last = $null
        if ($recent.Count) { $last = ($recent | ForEach-Object { [datetime]::Parse($_, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::RoundtripKind).ToUniversalTime() } | Sort-Object | Select-Object -Last 1) }
        if ($recent.Count -ge [int]$cfg.kicks_per_day) { $script:reasonsOut += "KICK_BUDGET_SPENT $task"; return }
        if ($last -and ($now - $last).TotalMinutes -lt [double]$cfg.kick_gap_min) { return }
        $kickTasks[$task] = $true
        $script:kicksOut += @{ task = $task; end = $end }
        $st.kicks[$task] = @($recent) + @($now.ToString("o"))
    }
    $script:reasonsOut = @(); $script:kicksOut = @()

    # heartbeats
    $critical = 0; $criticalStale = 0
    foreach ($b in @($obs.beats)) {
        if ($b.market_only -and -not $obs.market_open) { continue }
        if ($b.held) { continue }   # its task carries a TASK_HOLD marker: switched off on purpose
        $stale = ($null -eq $b.age_min) -or ([double]$b.age_min -gt [double]$b.max_age_min)
        if ($b.critical) { $critical++ }
        if ($stale) {
            $age = if ($null -eq $b.age_min) { "missing" } else { "{0:N0}m" -f [double]$b.age_min }
            $script:reasonsOut += "STALE $($b.name) ($age)"
            if ($b.critical) { $criticalStale++ }
            foreach ($t in @($b.kick)) { Want-Kick ([string]$t) $false }
        }
    }
    # tasks that stopped firing
    foreach ($t in @($obs.tasks)) {
        if ($null -eq $t.since_run_min) { continue }   # unmeasured: no action
        if ([double]$t.since_run_min -gt [double]$t.max_since_run_min) {
            $script:reasonsOut += ("TASK_IDLE {0} ({1:N0}m)" -f $t.name, [double]$t.since_run_min)
            Want-Kick ([string]$t.name) $true
        }
    }
    # terminals (only meaningful when a desktop exists; without one DESKTOP below owns it)
    if ($obs.desktop -and [int]$cfg.terminals_min -gt 0 -and [int]$obs.terminals -lt [int]$cfg.terminals_min) {
        $script:reasonsOut += "TERMINALS $($obs.terminals)/$($cfg.terminals_min)"
        foreach ($t in @($cfg.terminal_kick)) { Want-Kick ([string]$t) $false }
    }
    if ($null -ne $obs.disk_free_gb -and [double]$obs.disk_free_gb -lt [double]$cfg.disk_free_min_gb) {
        $script:reasonsOut += ("DISK_LOW {0:N1}GB (a reboot does not fix this; reported only)" -f [double]$obs.disk_free_gb)
    }

    $memBad = ($null -ne $obs.commit_free_pct -and [double]$obs.commit_free_pct -lt [double]$cfg.commit_free_min_pct) -or
              ($null -ne $obs.phys_free_mb -and [double]$obs.phys_free_mb -lt [double]$cfg.phys_free_min_mb)
    if ($memBad) { $st.mem = [int]$st.mem + 1; $script:reasonsOut += ("MEMORY commit_free {0:N1}% phys_free {1:N0}MB (strike {2})" -f [double]$obs.commit_free_pct, [double]$obs.phys_free_mb, $st.mem) } else { $st.mem = 0 }
    $deskBad = (-not $obs.desktop)
    if ($deskBad) {
        if ($obs.autologon) { $st.desktop = [int]$st.desktop + 1; $script:reasonsOut += "NO_DESKTOP (strike $($st.desktop))" }
        else { $st.desktop = 0; $script:reasonsOut += "NO_DESKTOP and auto-logon is OFF: a reboot would not bring MT5 back" }
    } else { $st.desktop = 0 }
    $wedged = ($critical -gt 0 -and $criticalStale -eq $critical)
    if ($wedged) { $st.wedged = [int]$st.wedged + 1; $script:reasonsOut += "WEDGED all $critical critical beats stale (strike $($st.wedged))" } else { $st.wedged = 0 }

    $why = $null
    if ($st.mem -ge [int]$cfg.mem_strikes) { $why = "MEMORY" }
    elseif ($st.desktop -ge [int]$cfg.desktop_strikes) { $why = "DESKTOP" }
    elseif ($st.wedged -ge [int]$cfg.wedged_strikes) { $why = "WEDGED" }

    $reboot = $false; $verdict = if ($script:reasonsOut.Count) { "DEGRADED" } else { "OK" }
    if ($why) {
        $lastReboot = $null
        if ($st.reboots.Count) { $lastReboot = [datetime]::Parse($st.reboots[-1], [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::RoundtripKind).ToUniversalTime() }
        if ([double]$obs.uptime_min -lt [double]$cfg.boot_grace_min) { $verdict = "REBOOT_WANTED_BOOT_GRACE" }
        elseif ($obs.hold) { $verdict = "REBOOT_WANTED_HOLD" }
        elseif ($st.reboots.Count -ge [int]$cfg.max_reboots_7d) { $verdict = "REBOOT_DEFERRED_BUDGET" }
        elseif ($lastReboot -and ($now - $lastReboot).TotalHours -lt [double]$cfg.min_reboot_gap_h) { $verdict = "REBOOT_DEFERRED_BUDGET" }
        else {
            $reboot = $true; $verdict = "REBOOTING"
            $st.reboots = @($st.reboots) + @($now.ToString("o"))
            $st.mem = 0; $st.desktop = 0; $st.wedged = 0
        }
    }
    return @{ verdict = $verdict; reasons = @($script:reasonsOut); kicks = @($script:kicksOut)
              reboot = $reboot; reboot_reason = $why; state = $st }
}

# ---------------------------------------------------------------- measurements (Windows only)
function Initialize-Native {
    if ("QuantBox.Recover" -as [type]) { return }
    Add-Type -Namespace QuantBox -Name Recover -MemberDefinition @'
[StructLayout(LayoutKind.Sequential)] public struct MEMSTAT {
  public uint dwLength; public uint dwMemoryLoad; public ulong ullTotalPhys; public ulong ullAvailPhys;
  public ulong ullTotalPageFile; public ulong ullAvailPageFile; public ulong ullTotalVirtual;
  public ulong ullAvailVirtual; public ulong ullAvailExtendedVirtual; }
[DllImport("kernel32.dll", SetLastError=true)] public static extern bool GlobalMemoryStatusEx(ref MEMSTAT m);
[DllImport("kernel32.dll")] public static extern ulong GetTickCount64();
'@
}

function Get-Memory {
    Initialize-Native
    $m = New-Object QuantBox.Recover+MEMSTAT
    $m.dwLength = [uint32][Runtime.InteropServices.Marshal]::SizeOf($m)
    if (-not [QuantBox.Recover]::GlobalMemoryStatusEx([ref]$m)) { return $null }
    return @{ total_phys_mb = [math]::Round($m.ullTotalPhys / 1MB); phys_free_mb = [math]::Round($m.ullAvailPhys / 1MB)
              commit_limit_mb = [math]::Round($m.ullTotalPageFile / 1MB); commit_free_mb = [math]::Round($m.ullAvailPageFile / 1MB)
              commit_free_pct = [math]::Round(100.0 * $m.ullAvailPageFile / [math]::Max(1, $m.ullTotalPageFile), 2) }
}

function Get-FileAgeMin([string] $path, [string] $deskRoot, [datetime] $now) {
    $p = if ([IO.Path]::IsPathRooted($path)) { $path } else { Join-Path $deskRoot $path }
    try { return [math]::Round(($now - (Get-Item -LiteralPath $p -Force -ErrorAction Stop).LastWriteTimeUtc).TotalMinutes, 1) } catch { return $null }
}

function Get-TaskSinceRunMin([string] $name, [datetime] $now) {
    try {
        $rows = @(& schtasks.exe /Query /TN $name /V /FO CSV 2>$null | ConvertFrom-Csv)
        if (-not $rows.Count) { return $null }
        $last = [string]$rows[0].'Last Run Time'
        if (-not $last -or $last -match 'N/A|1999') { return $null }
        $dt = [datetime]::Parse($last, [Globalization.CultureInfo]::CurrentCulture)
        return [math]::Round(($now - $dt.ToUniversalTime()).TotalMinutes, 1)
    } catch { return $null }
}

function Test-AutoLogon {
    try { return ([string](Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon' -ErrorAction Stop).AutoAdminLogon -eq '1') } catch { return $false }
}

function Write-Ledger([string] $dir, [hashtable] $row) {
    $row["at"] = (Get-Date).ToUniversalTime().ToString("o")
    try { Add-Content -LiteralPath (Join-Path $dir "ledger.jsonl") -Value ($row | ConvertTo-Json -Compress -Depth 5) -Encoding utf8 } catch { }
}

function Send-Beat([string] $dir, [hashtable] $summary) {
    $f = Join-Path $dir "rescue.json"
    if (-not (Test-Path -LiteralPath $f)) { return "NOT_ARMED" }
    try {
        $r = Get-Content -LiteralPath $f -Raw | ConvertFrom-Json
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $null = Invoke-RestMethod -Method Post -Uri ($r.url.TrimEnd('/') + "/beat") -TimeoutSec 15 `
            -Headers @{ Authorization = "Bearer $($r.token)" } -ContentType "application/json" `
            -Body ($summary | ConvertTo-Json -Compress -Depth 4) -UseBasicParsing
        return "SENT"
    } catch { return "FAILED: $($_.Exception.Message)" }
}

function Invoke-Main {
    $now = (Get-Date).ToUniversalTime()
    $cfg = Get-Cfg $Config
    $dir = Join-Path $Root "recover"
    $null = New-Item -ItemType Directory -Force -Path $dir -ErrorAction SilentlyContinue
    $stateFile = Join-Path $dir "state.json"
    $state = @{}
    try { $j = Get-Content -LiteralPath $stateFile -Raw -ErrorAction Stop | ConvertFrom-Json
          foreach ($p in $j.PSObject.Properties) { $state[$p.Name] = $p.Value } } catch { }

    Initialize-Native
    $mem = Get-Memory
    $disk = $null
    try { $disk = [math]::Round((New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($cfg.desk_root))).AvailableFreeSpace / 1GB, 1) } catch { }
    $beats = @(); foreach ($b in @($cfg.beats)) {
        $beats += @{ name = $b.name; age_min = (Get-FileAgeMin $b.path $cfg.desk_root $now); max_age_min = $b.max_age_min
                     critical = [bool]$b.critical; market_only = [bool]$b.market_only; kick = @($b.kick)
                     held = [bool](@($b.kick) | Where-Object { $_ -and (Test-Path -LiteralPath (Join-Path $cfg.desk_root "desks\mt5\data\TASK_HOLD_$_")) }) } }
    $tasks = @(); foreach ($t in @($cfg.tasks)) {
        $tasks += @{ name = $t.name; since_run_min = (Get-TaskSinceRunMin $t.name $now); max_since_run_min = $t.max_since_run_min } }
    $obs = @{
        uptime_min = [math]::Round([QuantBox.Recover]::GetTickCount64() / 60000.0, 1)
        autologon = (Test-AutoLogon)
        desktop = [bool](@(Get-Process -Name explorer -ErrorAction SilentlyContinue | Where-Object { $_.SessionId -gt 0 }).Count)
        terminals = @(Get-Process -Name terminal64 -ErrorAction SilentlyContinue).Count
        commit_free_pct = $(if ($mem) { $mem.commit_free_pct } else { $null })
        phys_free_mb = $(if ($mem) { $mem.phys_free_mb } else { $null })
        disk_free_gb = $disk
        market_open = (Test-MarketOpen $now)
        hold = (Test-Path -LiteralPath (Join-Path $Root "RECOVER_HOLD"))
        beats = $beats; tasks = $tasks
    }
    $d = Get-RecoverDecision $obs $state $cfg $now

    foreach ($k in $d.kicks) {
        if ($DryRun) { continue }
        if ($k.end) { & schtasks.exe /End /TN $k.task 2>&1 | Out-Null }
        $out = (& schtasks.exe /Run /TN $k.task 2>&1 | Out-String).Trim()
        Write-Ledger $dir @{ action = "kick"; task = $k.task; end = $k.end; exit = $LASTEXITCODE; out = $out }
    }
    $summary = @{ at = $now.ToString("o"); host = $env:COMPUTERNAME; verdict = $d.verdict; reasons = $d.reasons
                  uptime_min = $obs.uptime_min; desktop = $obs.desktop; autologon = $obs.autologon
                  terminals = $obs.terminals; memory = $mem; disk_free_gb = $disk; hold = $obs.hold
                  reboots_7d = @($d.state.reboots).Count; dry_run = [bool]$DryRun; beats = $beats; tasks = $tasks }
    if (-not $DryRun) { $summary.beat = Send-Beat $dir @{ at = $summary.at; host = $summary.host; verdict = $d.verdict
                                                         reasons = $d.reasons; uptime_min = $obs.uptime_min; terminals = $obs.terminals
                                                         desktop = $obs.desktop; commit_free_pct = $obs.commit_free_pct; disk_free_gb = $disk } }
    try { ($summary | ConvertTo-Json -Depth 6) | Set-Content -LiteralPath (Join-Path $dir "status.json") -Encoding utf8 } catch { }
    if ($DryRun) { $summary | ConvertTo-Json -Depth 6; return }
    try { ($d.state | ConvertTo-Json -Depth 6) | Set-Content -LiteralPath $stateFile -Encoding utf8 } catch { }

    if ($d.reboot) {
        Write-Ledger $dir @{ action = "reboot"; reason = $d.reboot_reason; reasons = $d.reasons; uptime_min = $obs.uptime_min }
        & shutdown.exe /r /t 120 /d p:4:1 /c ("Quant-BoxRecover: " + $d.reboot_reason) 2>&1 | Out-Null
    } elseif ($d.verdict -ne "OK") {
        Write-Ledger $dir @{ action = "observe"; verdict = $d.verdict; reasons = $d.reasons }
    }
}

if (-not $NoMain) {
    # one copy at a time; a pass that overlaps the previous one does nothing
    $mutex = New-Object System.Threading.Mutex($false, "Global\Quant-BoxRecover")
    $owned = $false
    try { $owned = $mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $owned = $true }
    if (-not $owned) { exit 0 }
    try { Invoke-Main } finally { $mutex.ReleaseMutex() }
}
