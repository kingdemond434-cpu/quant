# GAP DIGEST 2026-12-05T18:34:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 783.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 2; E[dlogW] 29.88 bp/day)
2. [risk] box.disk_queue = {"now": 2.9353, "mean_5m": 48.071, "p95_5m": 61.2156, "max_1h": 4164.079, "sec_per_xfer_5m": 0.029, "xfers_per_s_5m": 22 (target <= 4.0 (5-min  -- ALARM: queue 48.071 > 4.0 (repair tried: Claude fix runs: 1; E[dlogW] 24.9 bp/day)
3. [execution] E8-Executor last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.78 bp/day)
4. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
5. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T18:30:35+00:00"} (target producing) -- status MARKET_CLOSED; 2 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
6. [judge] convert.cell_types_unsupported = {"types": 36, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 22, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
7. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 35267 verdicts in 24h; newest verdict 2026-12-05T18:32:30+00:00 (-0.0 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.94 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
9. [risk] disk free 10.18% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
10. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.82 bp/day)

Scoreboard: 1008/1647 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
