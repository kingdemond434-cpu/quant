# GAP DIGEST 2026-12-23T15:53:24+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] deploy.release_accepted = false (target True) -- running a9369c574e6d carries 40 path(s) the sealed release 60cea76da9e6 never named: ['desks/mt5/mt5desk/contract_terms_diff.py', 'desks/mt5/mt5desk/f (repair tried: Claude fix runs: 2; E[dlogW] 29.97 bp/day)
2. [risk] box.disk_queue = {"now": 29.0157, "mean_5m": 56.266, "p95_5m": 200.1667, "max_1h": 471.232, "sec_per_xfer_5m": 0.05, "xfers_per_s_5m": 11 (target <= 4.0 (5-min  -- ALARM: queue 56.266 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
3. [execution] log_growth.ftmo.7d = -0.030624 (target > 0) -- vs the snapshot at 2026-12-16T15:44:20+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.36 bp/day)
4. [execution] crowd.book_fresh = "410 min" (target < 2 h) -- job supervisor row lane_crowd stalled (repair tried: Claude fix runs: 0; E[dlogW] 17.98 bp/day)
5. [execution] edges_macro_fusion_sweep.json 38.0 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
6. [execution] release_smoke.json 6.8 h old against a learned 65-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
7. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 61.03, "cpu_max_stall_ms_p95": 85.16, "disk_write_fsync_ms_p95": 2747.366, "pdh_sec_per_write_ms_p (target every bou -- cpu_ready_pct p95 61.03 > 20.0; disk_write_fsync_ms p95 2747.366 > 50.0; pdh_sec_per_read_ms p95 218.92 > 50.0 (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
9. [judge] candidates_created.24h = 8426 (target 195312) -- JUDGING_THROUGHPUT.json 64 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 14.34 bp/day)
10. [risk] DISK_RECLAIM.json 245.6 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)

Scoreboard: 1046/1764 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, compiler.forest_unprocessed, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok
