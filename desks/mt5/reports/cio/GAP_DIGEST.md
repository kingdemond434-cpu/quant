# GAP DIGEST 2026-12-08T14:54:11+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 4645.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 5; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 12.5524, "mean_5m": 22.824, "p95_5m": 40.9914, "max_1h": 4305.939, "sec_per_xfer_5m": 0.02, "xfers_per_s_5m": 11 (target <= 4.0 (5-min  -- ALARM: queue 22.824 > 4.0 (repair tried: Claude fix runs: 4; E[dlogW] 24.95 bp/day)
3. [execution] alloc.full_solve_last = {"at": {"ftmo": "2026-12-08T06:19:43+00:00", "e8": "2026-12-06T21:26:44+00:00"}, "age_s": {"ftmo": 16334, "e8": 134713}} (target one nig -- full solves only in the 20-24 UTC window (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
4. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-07T15:13:50+00:00"} (target producing) -- 1181 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 60, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 37, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
6. [judge] judge.cost_unmeasured_fails = {"cells": 574, "only_failure": 0, "by_symbol": {"USDCHF": 155, "EURAUD": 150, "EURGBP": 141, "AUDUSD": 128}} (target 0) -- cost gate failed closed on an unpriced symbol (registry gap), latest sweep report (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
7. [risk] disk free 7.32% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
8. [execution] E8_BOOK.json 4.1 h old against a learned 64-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.93 bp/day)
9. [execution] E8_GOLD.json 4.0 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.93 bp/day)
10. [execution] E8_HEADROOM.json 4.4 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.93 bp/day)

Scoreboard: 1141/1592 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled
