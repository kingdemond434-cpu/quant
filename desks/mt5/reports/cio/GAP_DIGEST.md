# GAP DIGEST 2026-12-16T20:43:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 23.5342, "mean_5m": 374.179, "p95_5m": 904.04, "max_1h": 10650.915, "sec_per_xfer_5m": 0.154, "xfers_per_s_5m":  (target <= 4.0 (5-min  -- ALARM: queue 374.179 > 4.0 (repair tried: Claude fix runs: 11; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 60.63, "cpu_max_stall_ms_p95": 68.71, "disk_write_fsync_ms_p95": 66544.003, "pdh_sec_per_write_ms_ (target every bou -- cpu_ready_pct p95 60.63 > 20.0; disk_write_fsync_ms p95 66544.003 > 50.0; pdh_sec_per_write_ms p95 305.374 > 50.0; pdh_sec_per_read_ms p95 312.661 > 5 (repair tried: Claude fix runs: 4; E[dlogW] 19.98 bp/day)
3. [execution] E8_DAILY_EXPOSURE.json 15.5 h old against a learned 116-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [execution] edges_macro_fusion_sweep.json 103.8 h old against a learned 457-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
5. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 4456.6, "idle_now_s": null, "building_now": true, "recent_gaps_s": [4762.1, 3745.8, 4087.5, 4456.6, 582 (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 2; E[dlogW] 14.98 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
7. [judge] candidates_created.24h = 19622 (target 156250) -- JUDGING_THROUGHPUT.json 28 min old; floor 100k/day +25%/wk from 11-26 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.1 bp/day)
8. [judge] judge.first_verdicts_per_build_hour = 643.1 (target 4167) -- cells of this sweep that reached the gates (>= 60 days) per hour of build_shards; the slice is never-judged first (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.67 bp/day)
9. [risk] DEEPENING_MEMORY_GUARD.json 95.8 h old against a learned 118-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
10. [judge] judge.first_verdicts_24h = 24104 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.37 bp/day)

Scoreboard: 989/1788 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, compiler.forest_unprocessed, coverage_map.cells_ok, coverage_map.stat.books
