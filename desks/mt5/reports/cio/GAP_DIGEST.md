# GAP DIGEST 2026-12-05T23:37:24+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1089.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 2; E[dlogW] 29.91 bp/day)
2. [risk] box.disk_queue = {"now": 3.597, "mean_5m": 25.369, "p95_5m": 22.3086, "max_1h": 1870.99, "sec_per_xfer_5m": 0.017, "xfers_per_s_5m": 2083 (target <= 4.0 (5-min  -- ALARM: queue 25.369 > 4.0 (repair tried: Claude fix runs: 1; E[dlogW] 24.93 bp/day)
3. [execution] alloc.overlaps = {"overlap_passes_1h": 136, "cores_mean_1h": 1.1, "cores_max_1h": 1.8} (target 0 FTMO+E8 overlapping passes/h) -- one cross-venue lock (prop_allocator_sched) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 16.95 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T23:35:33+00:00"} (target producing) -- status MARKET_CLOSED; 0 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
6. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 103141 verdicts in 24h; newest verdict 2026-12-05T23:32:59+00:00 (0.0 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.96 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
8. [risk] disk free 9.82% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
9. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.83 bp/day)
10. [judge] convert.untestable_in = {"cells": 26770, "by_reason": {"short_history_after_cut": 8723, "lockbox_consumed_history": 6319, "no_signals": 11438, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.34 bp/day)

Scoreboard: 1106/1650 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built, brain.components_covered
