# GAP DIGEST 2026-12-05T19:34:28+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 843.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 2; E[dlogW] 29.88 bp/day)
2. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
3. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T19:30:32+00:00"} (target producing) -- status MARKET_CLOSED; 2 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
4. [judge] convert.cell_types_unsupported = {"types": 36, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 22, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
5. [judge] judge.cost_unmeasured_fails = {"cells": 317, "only_failure": 0, "by_symbol": {"NZDUSD": 75, "USDJPY": 71, "EURUSD": 46, "CADCHF": 45, "USDCAD": 44, "G (target 0 -- cost gate failed closed on an unpriced symbol (registry gap), latest sweep report (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
6. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 39796 verdicts in 24h; newest verdict 2026-12-05T18:42:18+00:00 (0.8 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.94 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
8. [risk] disk free 10.14% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
9. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.83 bp/day)
10. [judge] judge.first_verdicts_24h = 13666 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.9 bp/day)

Scoreboard: 1032/1650 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
