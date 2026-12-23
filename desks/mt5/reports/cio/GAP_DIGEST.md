# GAP DIGEST 2026-12-23T18:55:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 1384.0542, "mean_5m": 622.846, "p95_5m": 4149.6858, "max_1h": 4834.801, "sec_per_xfer_5m": 0.359, "xfers_per_s_5 (target <= 4.0 (5-min  -- ALARM: queue 622.846 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 54.4, "cpu_max_stall_ms_p95": 55.28, "disk_write_fsync_ms_p95": 1051.956, "pdh_sec_per_write_ms_p9 (target every bou -- cpu_ready_pct p95 54.4 > 20.0; disk_write_fsync_ms p95 1051.956 > 50.0; disk_read_ms p95 30.977 > 20.0; pdh_sec_per_read_ms p95 841.628 > 50.0 (repair tried: Claude fix runs: 6; E[dlogW] 19.98 bp/day)
3. [execution] log_growth.ftmo.7d = -0.030684 (target > 0) -- vs the snapshot at 2026-12-16T18:39:54+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.39 bp/day)
4. [execution] crowd.book_fresh = "591 min" (target < 2 h) -- job supervisor row lane_crowd stalled (repair tried: Claude fix runs: 0; E[dlogW] 17.98 bp/day)
5. [execution] edges_macro_fusion_sweep.json 41.1 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
6. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 7755.2, "idle_now_s": null, "building_now": true, "recent_gaps_s": [6359.6, 7755.2, 6388.4, 8858.8, 227 (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
8. [judge] candidates_created.24h = 8312 (target 195312) -- JUDGING_THROUGHPUT.json 78 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 14.35 bp/day)
9. [allocator] box.reserved_cores_busy_pct = {"reserved": [0, 1], "busy_pct_5m": 92.7, "allocator_cores_busy_pct_5m": 87.9, "enabled": true} (target < 80.0% (5-min mean)) -- cores 0-1 kept for Windows, RDP and Claude: no research/judge/allocator mask includes them (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.69 bp/day)
10. [risk] DISK_RECLAIM.json 248.7 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)

Scoreboard: 1053/1786 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok, coverage_map.stat.books
