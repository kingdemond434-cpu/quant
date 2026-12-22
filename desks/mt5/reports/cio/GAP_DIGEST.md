# GAP DIGEST 2026-12-22T20:40:24+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 78.4751, "mean_5m": 139.799, "p95_5m": 250.3148, "max_1h": 753.109, "sec_per_xfer_5m": 0.064, "xfers_per_s_5m":  (target <= 4.0 (5-min  -- ALARM: queue 139.799 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 89.26, "cpu_max_stall_ms_p95": 293.66, "disk_write_fsync_ms_p95": 7698.018, "pdh_sec_per_write_ms_ (target every bou -- cpu_ready_pct p95 89.26 > 20.0; cpu_max_stall_ms p95 293.66 > 100.0; timer_overshoot_ms_p95 p95 197.777 > 50.0; disk_write_fsync_ms p95 7698.018 > 50. (repair tried: Claude fix runs: 6; E[dlogW] 24.98 bp/day)
3. [execution] E8_DAILY_EXPOSURE.json 15.6 h old against a learned 240-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [judge] convert.cell_types_unsupported = {"types": 39, "by_kind": {"new_family": 16, "sparse_before_cut": 23}, "not_judge_gaps": {"refused_by_policy": 7, "awaiti (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 7; E[dlogW] 14.98 bp/day)
5. [risk] DISK_RECLAIM.json 226.3 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
6. [judge] judge.testable_share = {"share": 0.1944, "built": 16262, "gated": 3161, "set_aside": 14831} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.34 bp/day)
7. [risk] retired-pass job J01 board, invariants I1-I16, fault diff FAILING -- system_board.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)
8. [risk] retired-pass job J06 unused / unwired sweep FAILING -- unused_sweep.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)
9. [risk] retired-pass job J11 coverage REDs, idea-queue hygiene, ask re-score FAILING -- ask_ledger.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)
10. [judge] judge.build_core_utilisation = 0.2773 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.61 bp/day)

Scoreboard: 1027/1807 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok
