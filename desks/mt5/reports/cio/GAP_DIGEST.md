# GAP DIGEST 2026-12-07T22:08:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 3879.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [execution] executor.ftmo_gold = "CLOCK_MISMATCH" (target OK (not NO_BOOK)) -- the FTMO server clock is unreadable: a tick +1.90h off the box clock is not the server clock (not within 300s of a whole-hour offset) (report 5 min ol (repair tried: Claude fix runs: 1; E[dlogW] 29.94 bp/day)
3. [execution] alloc.overlaps = {"overlap_passes_1h": 225, "cores_mean_1h": 1.12, "cores_max_1h": 1.72} (target 0 FTMO+E8 overlapping passes/h) -- one cross-venue lock (prop_allocator_sched) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 28.07 bp/day)
4. [risk] box.disk_queue = {"now": 37996.9317, "mean_5m": 10623.8, "p95_5m": 91890.9916, "max_1h": 171488.643, "sec_per_xfer_5m": 3.61, "xfers_per_ (target <= 4.0 (5-min  -- ALARM: queue 10623.8 > 4.0 (repair tried: Claude fix runs: 3; E[dlogW] 24.95 bp/day)
5. [execution] E8-Executor last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.84 bp/day)
6. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-07T15:13:50+00:00"} (target producing) -- 412 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
7. [judge] convert.cell_types_unsupported = {"types": 58, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 35, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
8. [risk] disk free 9.39% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
9. [judge] judge.testable_share = {"share": 0.0267, "built": 29751, "gated": 794, "set_aside": 20822} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.47 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 31.2 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.47 bp/day)

Scoreboard: 1199/1688 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, compiler.forest_unprocessed, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled
