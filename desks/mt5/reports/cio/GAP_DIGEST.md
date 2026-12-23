# GAP DIGEST 2026-12-23T16:54:04+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 28.5777, "mean_5m": 33.488, "p95_5m": 58.5382, "max_1h": 313.211, "sec_per_xfer_5m": 0.027, "xfers_per_s_5m": 13 (target <= 4.0 (5-min  -- ALARM: queue 33.488 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
2. [execution] log_growth.ftmo.7d = -0.030833 (target > 0) -- vs the snapshot at 2026-12-16T16:46:00+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.48 bp/day)
3. [execution] crowd.book_fresh = "468 min" (target < 2 h) -- job supervisor row lane_crowd stalled (repair tried: Claude fix runs: 0; E[dlogW] 17.98 bp/day)
4. [execution] edges_macro_fusion_sweep.json 39.0 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
5. [execution] release_smoke.json 7.7 h old against a learned 65-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
6. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 6502.6, "idle_now_s": 4751.6, "building_now": false, "recent_gaps_s": [6502.6, 6359.6, 7755.2, 6388.4,  (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
8. [risk] DISK_RECLAIM.json 246.5 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
9. [execution] log_growth.ftmo.today = -0.0198 (target > 0) -- vs today's day-start equity (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.87 bp/day)
10. [risk] retired-pass job J01 board, invariants I1-I16, fault diff FAILING -- system_board.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.24 bp/day)

Scoreboard: 1035/1765 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok, coverage_map.stat.books
