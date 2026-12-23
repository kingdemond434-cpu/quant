# GAP DIGEST 2026-12-23T06:46:46+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 90.5316, "mean_5m": 129.24, "p95_5m": 397.8902, "max_1h": 343.884, "sec_per_xfer_5m": 0.054, "xfers_per_s_5m": 2 (target <= 4.0 (5-min  -- ALARM: queue 129.24 > 4.0 (repair tried: Claude fix runs: 16; E[dlogW] 24.98 bp/day)
2. [execution] deploy.landing_latency = {"last_min": 9.5, "p50_24h_min": 3.2, "max_24h_min": 84.7, "landed_24h": 154, "pending": [{"sha": "648ef67c992d", "pushe (target <= 10. -- last 9.5 min, worst pending 33.6 min (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 16.78 bp/day)
3. [execution] edges_macro_fusion_sweep.json 28.8 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [judge] convert.cell_types_unsupported = {"types": 39, "by_kind": {"new_family": 16, "sparse_before_cut": 23}, "not_judge_gaps": {"refused_by_policy": 7, "awaiti (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 7; E[dlogW] 14.98 bp/day)
5. [judge] judge.idle_seconds_between_builds = {"median_gap_s": 6502.6, "idle_now_s": null, "building_now": true, "recent_gaps_s": [37111.4, 6502.6, 6359.6, 7755.2, 63 (ta -- gap between one build wave's end and the next one's start (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
7. [judge] candidates_created.24h = 6648 (target 195312) -- JUDGING_THROUGHPUT.json 60 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 14.48 bp/day)
8. [risk] DEEPENING_MEMORY_GUARD.json 16.9 h old against a learned 171-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
9. [risk] DISK_RECLAIM.json 236.4 h old against a learned 3503-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
10. [judge] judge.first_verdicts_24h = 21212 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.81 bp/day)

Scoreboard: 1043/1752 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok
