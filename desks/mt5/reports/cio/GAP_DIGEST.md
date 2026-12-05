# GAP DIGEST 2026-12-05T12:30:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 417.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 29.85 bp/day)
2. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
3. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T12:25:32+00:00"} (target producing) -- status MARKET_CLOSED; 1 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
4. [judge] convert.untestable_in = {"cells": 51042, "by_reason": {"no_economic_prior": 70, "untradeable_symbol": 21199, "no_signals": 15583, "short_history (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
5. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 582 verdicts in 24h; newest verdict 2026-12-05T12:04:02+00:00 (0.3 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.93 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
7. [judge] factory.cells_judged_24h = 225 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.89 bp/day)
8. [risk] disk free 10.2% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
9. [judge] judge.first_verdicts_24h = 580 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.84 bp/day)
10. [judge] judge.first_verdicts_per_day_vs_100k = {"24h": 580, "1h_x24": 8568, "before_24h": 473, "before_at": "2026-12-04T22:40Z", "pct_of_target": 0.58, "ladder": [1000  -- JUDGING_THROUGHPUT.json 4 min old; flat 100k target (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.84 bp/day)

Scoreboard: 851/1618 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
