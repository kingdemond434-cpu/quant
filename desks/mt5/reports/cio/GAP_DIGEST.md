# GAP DIGEST 2026-12-05T09:27:28+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] deploy.release_accepted = false (target True) -- running b8970ba79f71 carries 4 path(s) the sealed release 240585573ec4 never named: ['desks/mt5/research/discovery_compiler.py', 'desks/mt5/tests/test (repair tried: Claude fix runs: 2; E[dlogW] 29.79 bp/day)
2. [risk] box.disk_queue = {"now": 23.4983, "mean_5m": 36.556, "p95_5m": 211.7796, "max_1h": 892.864, "sec_per_xfer_5m": 0.04, "xfers_per_s_5m": 10 (target <= 4.0 (5-min  -- ALARM: queue 36.556 > 4.0 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 24.82 bp/day)
3. [execution] book_fresh.fusion = 233.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 21.92 bp/day)
4. [execution] decay.columns_covered = {"prop": 47, "prop_live": 131, "fusion_decay_monitor": 87} (target every live prop column) -- uncovered: ['AUDCAD_clock_transition_asia', 'AUDCAD_cross_asset_residual_asia', 'AUDCAD_formula_asia', 'BTCUSD_cross_asset_residual_asia', 'CHFJPY_ove (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 19.1 bp/day)
5. [allocator] box.reserved_cores_busy_pct = {"reserved": [0, 1], "busy_pct_5m": 96.3, "allocator_cores_busy_pct_5m": 100.0, "enabled": true} (target < 80.0% (5-min mean)) -- cores 0-1 kept for Windows, RDP and Claude: no research/judge/allocator mask includes them (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 16.19 bp/day)
6. [judge] brain.ideas_survived_judge = 0 (target >= 1 per week) -- symbol|family passed the judge after the idea (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.89 bp/day)
7. [judge] candidates_created.24h = 26 (target 125000) -- JUDGING_THROUGHPUT.json 31 min old; floor 100k/day +25%/wk from 11-26 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.89 bp/day)
8. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T09:20:32+00:00"} (target producing) -- status MARKET_CLOSED; 3 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.89 bp/day)
9. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 225 verdicts in 24h; newest verdict 2026-12-05T07:47:01+00:00 (1.5 h ago) (repair tried: Claude fix runs: 1; E[dlogW] 14.89 bp/day)
10. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.89 bp/day)

Scoreboard: 702/1576 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
