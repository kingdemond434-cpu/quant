# GAP DIGEST 2026-12-24T10:46:47+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] executor.fusion_gateway = 544.6 (target pass <= 10 min ago) -- gateway passes; trading PARKED (GATEWAY_PAUSED, money withdrawn) (repair tried: Claude fix runs: 0; E[dlogW] 29.94 bp/day)
2. [execution] crowd.book_fresh = "787 min" (target < 2 h) -- job supervisor row lane_crowd stalled (repair tried: Claude fix runs: 0; E[dlogW] 17.96 bp/day)
3. [execution] MT5-FTMO-TerminalBoot last result 2 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.75 bp/day)
4. [execution] MT5-TerminalBoot last result 2 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.75 bp/day)
5. [execution] log_growth.ftmo.7d = -0.027833 (target > 0) -- vs the snapshot at 2026-12-17T10:27:53+00:00 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 16.67 bp/day)
6. [execution] cert_net_cache_e8.json 9.8 h old against a learned 55-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
7. [execution] cert_net_cache_ftmo.json 9.8 h old against a learned 64-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
8. [execution] release_smoke.json 14.1 h old against a learned 153-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
9. [execution] component.e8-executor = {"state": "idle", "last_output": "2026-12-24T10:25:10+00:00"} (target producing) -- 19 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
10. [execution] component.e8-gold-lane = {"state": "idle", "last_output": "2026-12-24T01:16:19+00:00"} (target producing) -- 568 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)

Scoreboard: 993/1782 sweeper rows OK; below: components_covered, component.miners, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, compiler.forest_unprocessed, core.legs_overdue, core.max_lag_vs_cadence
