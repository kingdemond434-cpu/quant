# GAP DIGEST 2026-12-05T08:26:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] deploy.release_accepted = false (target True) -- running c558b9913c81 carries 7 path(s) the sealed release fcf6fc6e9269 never named: ['desks/mt5/research/component_sweeper.py', 'desks/mt5/research/ma (repair tried: Claude fix runs: 2; E[dlogW] 29.76 bp/day)
2. [execution] decay.columns_covered = {"prop": 29, "prop_live": 139, "fusion_decay_monitor": 87} (target every live prop column) -- uncovered: ['AUDCAD_clock_transition_asia', 'AUDCAD_cross_asset_residual_asia', 'AUDCAD_formula_asia', 'BTCUSD_cross_asset_residual_asia', 'CADCHF_ove (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 23.55 bp/day)
3. [risk] box.disk_queue = {"now": 17.415, "mean_5m": 16.11, "p95_5m": 36.6078, "max_1h": 71.027, "sec_per_xfer_5m": 0.006, "xfers_per_s_5m": 2642. (target <= 4.0 (5-min  -- ALARM: queue 16.11 > 4.0 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 18.77 bp/day)
4. [execution] book_fresh.fusion = 177.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 18.42 bp/day)
5. [allocator] box.reserved_cores_busy_pct = {"reserved": [0, 1], "busy_pct_5m": 97.2, "allocator_cores_busy_pct_5m": 100.0, "enabled": true} (target < 80.0% (5-min mean)) -- cores 0-1 kept for Windows, RDP and Claude: no research/judge/allocator mask includes them (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.06 bp/day)
6. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T08:20:32+00:00"} (target producing) -- status MARKET_CLOSED; 4 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
7. [judge] factory.cells_judged_24h = 0 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
8. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 225 verdicts in 24h; newest verdict 2026-12-05T07:47:01+00:00 (0.6 h ago) (repair tried: Claude fix runs: 1; E[dlogW] 14.88 bp/day)
9. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
10. [risk] disk free 9.7% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.85 bp/day)

Scoreboard: 683/1569 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
