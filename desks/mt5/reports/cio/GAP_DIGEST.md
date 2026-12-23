# GAP DIGEST 2026-12-23T14:53:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] log_growth.ftmo.7d = -0.030683 (target > 0) -- vs the snapshot at 2026-12-16T14:47:29+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.39 bp/day)
2. [execution] crowd.book_fresh = "350 min" (target < 2 h) -- job supervisor row lane_crowd stalled (repair tried: Claude fix runs: 0; E[dlogW] 17.98 bp/day)
3. [execution] edges_macro_fusion_sweep.json 37.0 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [execution] release_smoke.json 5.7 h old against a learned 65-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
5. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 68.76, "cpu_max_stall_ms_p95": 69.17, "disk_write_fsync_ms_p95": 176.5, "pdh_sec_per_write_ms_p95" (target every bou -- cpu_ready_pct p95 68.76 > 20.0; disk_write_fsync_ms p95 176.5 > 50.0; pdh_sec_per_read_ms p95 69.441 > 50.0 (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
6. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 6502.6, "idle_now_s": null, "building_now": true, "recent_gaps_s": [6502.6, 6359.6, 7755.2, 6388.4, 885 (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
8. [judge] candidates_created.24h = 8426 (target 195312) -- JUDGING_THROUGHPUT.json 4 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 14.34 bp/day)
9. [allocator] box.reserved_cores_busy_pct = {"reserved": [0, 1], "busy_pct_5m": 93.0, "allocator_cores_busy_pct_5m": 96.6, "enabled": true} (target < 80.0% (5-min mean)) -- cores 0-1 kept for Windows, RDP and Claude: no research/judge/allocator mask includes them (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.99 bp/day)
10. [risk] DISK_RECLAIM.json 244.5 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)

Scoreboard: 1111/1763 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, compiler.forest_unprocessed, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok
