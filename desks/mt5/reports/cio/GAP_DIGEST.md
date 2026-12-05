# GAP DIGEST 2026-12-05T11:29:24+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 355.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 29.52 bp/day)
2. [allocator] box.reserved_cores_busy_pct = {"reserved": [0, 1], "busy_pct_5m": 98.4, "allocator_cores_busy_pct_5m": 100.0, "enabled": true} (target < 80.0% (5-min mean)) -- cores 0-1 kept for Windows, RDP and Claude: no research/judge/allocator mask includes them (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.29 bp/day)
3. [judge] allocator.evolution = {"variants_tested_24h": 953, "adopted_columns": 71, "last_adoption": "2026-12-05T10:47:50+00:00", "live_columns": 136} (target >= 1 varian -- status RUNNING; last {"action": "ADOPT", "at": "2026-12-05T10:47:50+00:00", "column": "NZDJPY_formula_asia", "size_mult": 2.0, "variant": "mg (report  (repair tried: Claude fix runs: 1; E[dlogW] 14.91 bp/day)
4. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
5. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T11:20:34+00:00"} (target producing) -- status MARKET_CLOSED; 5 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
6. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 225 verdicts in 24h; newest verdict 2026-12-05T07:47:01+00:00 (3.6 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.91 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
8. [judge] factory.cells_judged_24h = 225 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
9. [judge] judge.first_verdicts_24h = 223 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
10. [judge] judge.first_verdicts_per_day_vs_100k = {"24h": 223, "1h_x24": 0, "before_24h": 473, "before_at": "2026-12-04T22:40Z", "pct_of_target": 0.22, "ladder": [100000,  -- JUDGING_THROUGHPUT.json 19 min old; flat 100k target (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)

Scoreboard: 820/1606 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
