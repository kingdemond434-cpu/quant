# GAP DIGEST 2026-12-05T15:31:24+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 599.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 2; E[dlogW] 29.88 bp/day)
2. [risk] box.disk_queue = {"now": 27.0084, "mean_5m": 53.61, "p95_5m": 264.0077, "max_1h": 6541.16, "sec_per_xfer_5m": 0.022, "xfers_per_s_5m": 26 (target <= 4.0 (5-min  -- ALARM: queue 53.61 > 4.0 (repair tried: Claude fix runs: 1; E[dlogW] 24.9 bp/day)
3. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T15:25:32+00:00"} (target producing) -- status MARKET_CLOSED; 3 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
5. [judge] convert.untestable_in = {"cells": 53641, "by_reason": {"no_economic_prior": 70, "untradeable_symbol": 23947, "short_history_after_cut": 3876, "l (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
6. [judge] judge.cost_unmeasured_fails = {"cells": 177, "only_failure": 0, "by_symbol": {"CADCHF": 88, "EURUSD": 27, "NZDUSD": 24, "USDCAD": 16, "USDJPY": 11, "G (target 0 -- cost gate failed closed on an unpriced symbol (registry gap), latest sweep report (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
7. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 5150 verdicts in 24h; newest verdict 2026-12-05T14:49:19+00:00 (0.6 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.94 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
9. [risk] disk free 10.42% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.89 bp/day)
10. [judge] factory.cells_judged_24h = 582 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.85 bp/day)

Scoreboard: 891/1626 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
