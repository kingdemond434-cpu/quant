# GAP DIGEST 2026-12-23T05:46:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 358.5416, "mean_5m": 89.131, "p95_5m": 346.4846, "max_1h": 470.176, "sec_per_xfer_5m": 0.08, "xfers_per_s_5m": 1 (target <= 4.0 (5-min  -- ALARM: queue 89.131 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 65.15, "cpu_max_stall_ms_p95": 101.22, "disk_write_fsync_ms_p95": 1161.857, "pdh_sec_per_write_ms_ (target every bou -- cpu_ready_pct p95 65.15 > 20.0; cpu_max_stall_ms p95 101.22 > 100.0; disk_write_fsync_ms p95 1161.857 > 50.0; pdh_sec_per_read_ms p95 137.291 > 50.0 (repair tried: Claude fix runs: 6; E[dlogW] 19.98 bp/day)
3. [execution] edges_live.e8 = 1 (target >= 3 independent mechanisms) -- book keys ['gold_asia'] (repair tried: Claude fix runs: 2; E[dlogW] 19.98 bp/day)
4. [execution] edges_macro_fusion_sweep.json 27.9 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 39, "by_kind": {"new_family": 16, "sparse_before_cut": 23}, "not_judge_gaps": {"refused_by_policy": 7, "awaiti (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 7; E[dlogW] 14.98 bp/day)
6. [judge] judge.compiler_docket_fresh_h = 10.0 (target <= 6 h) -- miner_candidates.json: the only door from data/intelligence/** to the judge's docket (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
7. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 7755.2, "idle_now_s": 3955.3, "building_now": false, "recent_gaps_s": [37111.4, 6502.6, 6359.6, 7755.2] (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
9. [judge] candidates_created.24h = 6648 (target 195312) -- JUDGING_THROUGHPUT.json 0 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 14.48 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 15.9 h old against a learned 171-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)

Scoreboard: 1057/1822 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, compiler.forest_unprocessed, core.legs_overdue, core.max_lag_vs_cadence
