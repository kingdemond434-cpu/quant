# GAP DIGEST 2026-12-23T20:55:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] edges_live.e8 = 0 (target >= 3 independent mechanisms) -- book keys [] (repair tried: Claude fix runs: 2; E[dlogW] 29.97 bp/day)
2. [execution] executor.e8 = STOOD_DOWN -- risk engine: equity 2054 s old (> 900 s): no new risk until it is fresh (report 2 min old) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 29.97 bp/day)
3. [risk] box.disk_queue = {"now": 336.0275, "mean_5m": 94.815, "p95_5m": 336.0275, "max_1h": 1570.689, "sec_per_xfer_5m": 0.044, "xfers_per_s_5m": (target <= 4.0 (5-min  -- ALARM: queue 94.815 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
4. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 80.56, "cpu_max_stall_ms_p95": 154.53, "disk_write_fsync_ms_p95": 5927.771, "pdh_sec_per_write_ms_ (target every bou -- cpu_ready_pct p95 80.56 > 20.0; cpu_max_stall_ms p95 154.53 > 100.0; timer_overshoot_ms_p95 p95 90.406 > 50.0; disk_write_fsync_ms p95 5927.771 > 50.0 (repair tried: Claude fix runs: 6; E[dlogW] 24.98 bp/day)
5. [allocator] box.reserved_cores_busy_pct = {"reserved": [0, 1], "busy_pct_5m": 99.4, "allocator_cores_busy_pct_5m": 97.5, "enabled": true} (target < 80.0% (5-min mean)) -- cores 0-1 kept for Windows, RDP and Claude: no research/judge/allocator mask includes them (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 19.38 bp/day)
6. [execution] log_growth.ftmo.7d = -0.030551 (target > 0) -- vs the snapshot at 2026-12-16T20:47:52+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.31 bp/day)
7. [execution] E8_DAILY_EXPOSURE.json 15.7 h old against a learned 304-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
8. [execution] edges_macro_fusion_sweep.json 43.1 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
9. [execution] component.e8-executor = {"state": "failing", "last_output": "2026-12-23T20:50:12+00:00"} (target producing) -- status STOOD_DOWN; 2 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
10. [judge] convert.cell_types_unsupported = {"types": 40, "by_kind": {"new_family": 16, "sparse_before_cut": 24}, "not_judge_gaps": {"refused_by_policy": 7, "awaiti (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 7; E[dlogW] 14.98 bp/day)

Scoreboard: 1105/1856 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok, coverage_map.stat.books
