# GAP DIGEST 2026-12-23T19:55:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 861.6403, "mean_5m": 393.79, "p95_5m": 1205.4657, "max_1h": 8432.473, "sec_per_xfer_5m": 0.131, "xfers_per_s_5m" (target <= 4.0 (5-min  -- ALARM: queue 393.79 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 86.07, "cpu_max_stall_ms_p95": 282.07, "disk_write_fsync_ms_p95": 1005.72, "pdh_sec_per_write_ms_p (target every bou -- cpu_ready_pct p95 86.07 > 20.0; cpu_max_stall_ms p95 282.07 > 100.0; timer_overshoot_ms_p95 p95 98.846 > 50.0; disk_write_fsync_ms p95 1005.72 > 50.0; (repair tried: Claude fix runs: 6; E[dlogW] 24.98 bp/day)
3. [execution] log_growth.ftmo.7d = -0.030658 (target > 0) -- vs the snapshot at 2026-12-16T19:45:22+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.38 bp/day)
4. [execution] crowd.book_fresh = "650 min" (target < 2 h) -- job supervisor row lane_crowd stalled (repair tried: Claude fix runs: 0; E[dlogW] 17.98 bp/day)
5. [allocator] box.reserved_cores_busy_pct = {"reserved": [0, 1], "busy_pct_5m": 95.8, "allocator_cores_busy_pct_5m": 88.7, "enabled": true} (target < 80.0% (5-min mean)) -- cores 0-1 kept for Windows, RDP and Claude: no research/judge/allocator mask includes them (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 15.78 bp/day)
6. [execution] edges_macro_fusion_sweep.json 42.2 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
7. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 6388.4, "idle_now_s": null, "building_now": true, "recent_gaps_s": [6359.6, 7755.2, 6388.4, 8858.8, 227 (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
9. [judge] candidates_created.24h = 17589 (target 195312) -- JUDGING_THROUGHPUT.json 42 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 13.63 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 9.4 h old against a learned 171-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)

Scoreboard: 1056/1786 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok, coverage_map.stat.books
