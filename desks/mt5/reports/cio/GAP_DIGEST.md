# GAP DIGEST 2026-12-05T20:35:26+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 907.3 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 2; E[dlogW] 29.88 bp/day)
2. [risk] box.disk_queue = {"now": 77.1891, "mean_5m": 48.873, "p95_5m": 90.2693, "max_1h": 1479.81, "sec_per_xfer_5m": 0.018, "xfers_per_s_5m": 24 (target <= 4.0 (5-min  -- ALARM: queue 48.873 > 4.0 (repair tried: Claude fix runs: 1; E[dlogW] 24.9 bp/day)
3. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T20:30:32+00:00"} (target producing) -- status MARKET_CLOSED; 4 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
4. [judge] convert.cell_types_unsupported = {"types": 39, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 25, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
5. [judge] judge.cost_unmeasured_fails = {"cells": 673, "only_failure": 0, "by_symbol": {"EURUSD": 203, "USDCAD": 113, "GBPUSD": 108, "NZDUSD": 95, "CADCHF": 88, (target 0 -- cost gate failed closed on an unpriced symbol (registry gap), latest sweep report (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
6. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 68287 verdicts in 24h; newest verdict 2026-12-05T20:19:27+00:00 (0.2 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.94 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
8. [risk] disk free 10.12% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
9. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.83 bp/day)
10. [judge] convert.untestable_in = {"cells": 25942, "by_reason": {"short_history_after_cut": 7690, "no_signals": 11369, "lockbox_consumed_history": 6407, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.92 bp/day)

Scoreboard: 1083/1651 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
