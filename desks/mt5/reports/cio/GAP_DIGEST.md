# GAP DIGEST 2026-12-05T14:30:31+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 541.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 29.85 bp/day)
2. [risk] box.disk_queue = {"now": 98.6219, "mean_5m": 82.067, "p95_5m": 391.0345, "max_1h": 1533.885, "sec_per_xfer_5m": 0.044, "xfers_per_s_5m":  (target <= 4.0 (5-min  -- ALARM: queue 82.067 > 4.0 (repair tried: Claude fix runs: 1; E[dlogW] 24.88 bp/day)
3. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T14:25:31+00:00"} (target producing) -- status MARKET_CLOSED; 3 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
5. [judge] convert.untestable_in = {"cells": 53641, "by_reason": {"no_economic_prior": 70, "untradeable_symbol": 23947, "short_history_after_cut": 3876, "l (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
6. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 582 verdicts in 24h; newest verdict 2026-12-05T12:04:02+00:00 (2.4 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.93 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
8. [risk] disk free 10.08% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.89 bp/day)
9. [judge] factory.cells_judged_24h = 582 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.84 bp/day)
10. [judge] judge.first_verdicts_24h = 580 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.84 bp/day)

Scoreboard: 874/1629 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
