# GAP DIGEST 2026-12-07T21:07:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 3819.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [execution] decay.columns_covered = {"prop": 55, "prop_live": 159, "fusion_decay_monitor": 1133} (target every live prop column) -- uncovered: ['AUDCAD_formula_asia', 'BTCUSD_cross_asset_residual_asia', 'CHFJPY_overnight_gap_decay_asia', 'EURCHF_cross_asset_residual_asia', 'EURCHF_ (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 19.58 bp/day)
3. [risk] box.disk_queue = {"now": 17.2005, "mean_5m": 15.86, "p95_5m": 21.0378, "max_1h": 25.612, "sec_per_xfer_5m": 0.012, "xfers_per_s_5m": 1423 (target <= 4.0 (5-min  -- ALARM: queue 15.86 > 4.0 (repair tried: Claude fix runs: 3; E[dlogW] 18.49 bp/day)
4. [execution] MT5-E8Trades last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.84 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 58, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 35, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
6. [risk] disk free 9.5% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
7. [risk] DEEPENING_MEMORY_GUARD.json 30.2 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.47 bp/day)
8. [judge] convert.untestable_in = {"cells": 22997, "by_reason": {"short_history_after_cut": 7002, "lockbox_consumed_history": 2985, "no_signals": 12271, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.48 bp/day)
9. [judge] judge.build_core_utilisation = 0.227 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.39 bp/day)
10. [judge] judge.testable_share = {"share": 0.2251, "built": 29676, "gated": 6679, "set_aside": 26552} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.76 bp/day)

Scoreboard: 1185/1686 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, compiler.forest_unprocessed, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled
