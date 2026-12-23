# GAP DIGEST 2026-12-23T11:52:14+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 4.3105, "mean_5m": 15.434, "p95_5m": 62.2708, "max_1h": 689.767, "sec_per_xfer_5m": 0.013, "xfers_per_s_5m": 143 (target <= 4.0 (5-min  -- ALARM: queue 15.434 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 17.85 bp/day)
2. [execution] edges_macro_fusion_sweep.json 34.0 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
3. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 7755.2, "idle_now_s": null, "building_now": true, "recent_gaps_s": [37111.4, 6502.6, 6359.6, 7755.2, 63 (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
4. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
5. [risk] DISK_RECLAIM.json 241.5 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
6. [execution] log_growth.ftmo.7d = -0.019549 (target > 0) -- vs the snapshot at 2026-12-16T11:38:54+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.72 bp/day)
7. [risk] retired-pass job J01 board, invariants I1-I16, fault diff FAILING -- system_board.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)
8. [risk] retired-pass job J06 unused / unwired sweep FAILING -- unused_sweep.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)
9. [risk] retired-pass job J11 coverage REDs, idea-queue hygiene, ask re-score FAILING -- ask_ledger.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)
10. [allocator] ALPHA_CAPTURE_ALLOCATION_INTEL.json 328.8 h old against a learned 448-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 9.99 bp/day)

Scoreboard: 1114/1758 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, compiler.forest_unprocessed, core.legs_overdue, core.max_lag_vs_cadence
