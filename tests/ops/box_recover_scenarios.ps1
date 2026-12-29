. (Join-Path $PSScriptRoot "../../ops/box/box_recover.ps1") -NoMain
$cfg = Get-Cfg (Join-Path $PSScriptRoot "../../ops/box/box_recover.json")
$now = [datetime]::Parse("2026-12-29T15:00:00Z").ToUniversalTime()
function Obs($o) { $b=@{uptime_min=600;autologon=$true;desktop=$true;terminals=3;commit_free_pct=40;phys_free_mb=30000;disk_free_gb=100;market_open=$true;hold=$false;
  beats=@(@{name="stall_watch";age_min=3;max_age_min=30;critical=$true;market_only=$false;kick=@("MT5-StallWatch")},@{name="gateway";age_min=2;max_age_min=30;critical=$true;market_only=$true;kick=@("MT5-GatewayResident")});tasks=@(@{name="QuantForge-DashPush";since_run_min=2;max_since_run_min=20})}
  foreach($k in $o.Keys){$b[$k]=$o[$k]}; $b }
$d = Get-RecoverDecision (Obs @{}) @{} $cfg $now; "healthy: $($d.verdict) reboot=$($d.reboot) kicks=$($d.kicks.Count)"
# memory: 3 strikes then reboot
$s=@{}; for($i=0;$i -lt 3;$i++){ $d = Get-RecoverDecision (Obs @{commit_free_pct=1}) $s $cfg $now.AddMinutes(5*$i); $s=$d.state; "mem pass $i : $($d.verdict) $($d.reboot)" }
# budget: right after reboot, another mem crisis -> deferred
for($i=0;$i -lt 3;$i++){ $d = Get-RecoverDecision (Obs @{commit_free_pct=1}) $s $cfg $now.AddMinutes(60+5*$i); $s=$d.state }; "after reboot 1h: $($d.verdict)"
# boot grace
$d = Get-RecoverDecision (Obs @{commit_free_pct=1;uptime_min=10}) @{mem=5} $cfg $now; "grace: $($d.verdict)"
# stale stall_watch -> kick once, gap respected
$s=@{}; $d = Get-RecoverDecision (Obs @{beats=@(@{name="stall_watch";age_min=90;max_age_min=30;critical=$true;market_only=$false;kick=@("MT5-StallWatch")})}) $s $cfg $now; "kick: $($d.kicks.task -join ',') $($d.verdict)"; $s=$d.state
$d = Get-RecoverDecision (Obs @{beats=@(@{name="stall_watch";age_min=95;max_age_min=30;critical=$true;market_only=$false;kick=@("MT5-StallWatch")})}) $s $cfg $now.AddMinutes(5); "kick 5m later: $($d.kicks.Count) wedged=$($d.state.wedged)"
# wedged 6 passes -> reboot
for($i=2;$i -lt 8;$i++){ $d = Get-RecoverDecision (Obs @{beats=@(@{name="stall_watch";age_min=99;max_age_min=30;critical=$true;market_only=$false;kick=@("MT5-StallWatch")},@{name="gateway";age_min=$null;max_age_min=30;critical=$true;market_only=$true;kick=@()})}) $s $cfg $now.AddMinutes(5*$i); $s=$d.state }; "wedged: $($d.verdict) $($d.reboot_reason)"
# market closed: gateway stale ignored
$d = Get-RecoverDecision (Obs @{market_open=$false;beats=@(@{name="gateway";age_min=999;max_age_min=30;critical=$true;market_only=$true;kick=@("MT5-GatewayResident")})}) @{} $cfg $now; "closed: $($d.verdict) kicks=$($d.kicks.Count)"
# no desktop, autologon off -> no reboot
$s=@{}; for($i=0;$i -lt 5;$i++){ $d = Get-RecoverDecision (Obs @{desktop=$false;autologon=$false}) $s $cfg $now.AddMinutes(5*$i); $s=$d.state }; "noautologon: $($d.verdict) $($d.reboot)"
$s=@{}; for($i=0;$i -lt 3;$i++){ $d = Get-RecoverDecision (Obs @{desktop=$false}) $s $cfg $now.AddMinutes(5*$i); $s=$d.state }; "nodesktop: $($d.verdict) $($d.reboot_reason)"
# hold
$d = Get-RecoverDecision (Obs @{commit_free_pct=1;hold=$true}) @{mem=5} $cfg $now; "hold: $($d.verdict)"
# state round trip through JSON
$j = ($s | ConvertTo-Json -Depth 6) | ConvertFrom-Json; $s2=@{}; foreach($p in $j.PSObject.Properties){$s2[$p.Name]=$p.Value}
$d = Get-RecoverDecision (Obs @{commit_free_pct=1}) $s2 $cfg $now.AddHours(1); "json roundtrip: $($d.verdict) reboots=$($d.state.reboots.Count)"
