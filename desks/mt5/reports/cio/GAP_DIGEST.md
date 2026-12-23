# GAP DIGEST 2026-12-23T12:52:32+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 19.1294, "mean_5m": 250.027, "p95_5m": 2505.3935, "max_1h": 3149.535, "sec_per_xfer_5m": 0.182, "xfers_per_s_5m" (target <= 4.0 (5-min  -- ALARM: queue 250.027 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 53.52, "cpu_max_stall_ms_p95": 128.48, "disk_write_fsync_ms_p95": 88.875, "pdh_sec_per_write_ms_p9 (target every bou -- cpu_ready_pct p95 53.52 > 20.0; cpu_max_stall_ms p95 128.48 > 100.0; disk_write_fsync_ms p95 88.875 > 50.0; pdh_sec_per_read_ms p95 527.137 > 50.0 (repair tried: Claude fix runs: 6; E[dlogW] 19.98 bp/day)
3. [execution] edges_macro_fusion_sweep.json 35.0 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [execution] release_smoke.json 3.7 h old against a learned 65-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
5. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 7755.2, "idle_now_s": null, "building_now": true, "recent_gaps_s": [37111.4, 6502.6, 6359.6, 7755.2, 63 (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
7. [judge] candidates_created.24h = 8455 (target 195312) -- JUDGING_THROUGHPUT.json 20 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 14.34 bp/day)
8. [risk] DISK_RECLAIM.json 242.5 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
9. [execution] log_growth.ftmo.7d = -0.019992 (target > 0) -- vs the snapshot at 2026-12-16T12:43:56+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.98 bp/day)
10. [risk] retired-pass job J01 board, invariants I1-I16, fault diff FAILING -- system_board.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)

Scoreboard: 1115/1756 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, compiler.forest_unprocessed, core.legs_overdue, core.max_lag_vs_cadence
