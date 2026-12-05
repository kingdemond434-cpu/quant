# GAP DIGEST 2026-12-05T10:28:40+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 297.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 25.91 bp/day)
2. [risk] box.disk_queue = {"now": 162.1015, "mean_5m": 15.974, "p95_5m": 73.3403, "max_1h": 9074.761, "sec_per_xfer_5m": 0.01, "xfers_per_s_5m": 1 (target <= 4.0 (5-min  -- ALARM: queue 15.974 > 4.0 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.6 bp/day)
3. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T10:20:32+00:00"} (target producing) -- status MARKET_CLOSED; 3 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
5. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 225 verdicts in 24h; newest verdict 2026-12-05T07:47:01+00:00 (2.6 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.91 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
7. [judge] factory.cells_judged_24h = 225 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
8. [judge] judge.first_verdicts_24h = 223 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
9. [judge] judge.first_verdicts_per_day_vs_100k = {"24h": 223, "1h_x24": 0, "before_24h": 473, "before_at": "2026-12-04T22:40Z", "pct_of_target": 0.22, "ladder": [100000,  -- JUDGING_THROUGHPUT.json 2 min old; flat 100k target (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
10. [risk] disk free 9.24% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)

Scoreboard: 784/1597 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
