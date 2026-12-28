# Starting salinity from gauges: useful inland, uneven near the Bay

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-gauge-initialization.html) · Delta salinity · 2026-12-04 · completed

A single pre-origin gauge update reduced typical daily salinity errors in three historical cases, including at day 14. The storm case exposed a tradeoff: relative error improved while absolute error and several western stations worsened. This supports targeted initialization research, not enabling one unchanged update everywhere.

## Question

Can observations available at the start give our own transport solver a better salinity state that remains useful over the following 14 days?

## Method

Run paired free and once-initialized transport on identical own-solver water, with seven days of own-water warmup after historical archived-HYDRO warmup and conservative transfer to the expanded grid.

Keep the eight withheld validation stations and analysis settings fixed: 25-hour pre-origin means, 10 km spatial scale, error ratio 0.25 and the existing log-space rule. No post-origin gauge enters the analysis.

Use September 3, October 3 and November 2 origins, then a separately declared November 17 storm check. Future boundary forcing is known from the archive and mixes measured, estimated and reference terms; this is not an as-issued forecast test.

This page is a retrospective write-up of existing plans and results. The cases were not demonstrated to be independent of earlier exploratory work.

## Measured

Matched daily mean EC errors at all eight withheld stations; at least 48 of 96 quarter-hour observations per station-day.

Absolute and relative daily errors, station and day-specific harms, observation coverage, initialization increments and numerical inventories.

## Results

Mean relative error improved from 49.27% to 29.06% in September, 30.96% to 15.23% in October, and 23.06% to 13.74% in November. Day-14 relative reductions were 23.5%, 43.2% and 32.3%, respectively.

Absolute station-day MAE improved from 628.3 to 468.7, 827.9 to 627.0, and 610.2 to 514.5 uS/cm in those three cases. Six, seven and eight of eight stations improved.

Port Chicago worsened from 1,415.9 to 1,767.6 uS/cm in September and from 2,532.4 to 2,842.9 in October. Prisoners Point also worsened in September, from 9.47 to 11.40 uS/cm.

The storm case improved relative error from 18.06% to 12.85%, but absolute MAE worsened from 523.13 to 538.76 uS/cm. Only four of eight stations improved; Port Chicago, Collinsville, Antioch and Jersey Point worsened. Relative benefit declined to 3.3% on day 14, and day 10 worsened by 6.0%.

The three original cases each had 112 accepted station-days; the storm had 110 because Bacon Island lacked sufficient samples on days 3 and 4. No replacement stations or filled verification gaps were used.

## Physics

The state update is causal with respect to its input observations, and its explicit inventory change is tracked. This is a heuristic spatial salinity analysis, not a derived physical salt source or a validated ocean boundary correction.

## Prediction

Initialization can materially improve conditional 14-day salinity trajectories, especially inland, but the storm and coastal harms prevent a blanket forecast-superiority claim. Known future boundary inputs and latest-revised observations do not establish operational 14-day skill.

## Decision

Keep the analysis experimental; test boundary behavior and localization before any default change. Preserve all coastal and storm regressions in subsequent comparisons.

## Limitations

All 3,099 modeled ground cells remained dry, so these tests say nothing about actual flooded-cell salinity.

Old geometry, depth averaging, uncertain sources and latest-revised observations remain. Daily means do not validate tidal peaks or spill timing.

The inherited archive label does not mean every boundary flow was measured.

## Reproduction

Use tools/validation/assimilation/forecast_origin.py with explicit origin/end/warmup and conditional-observed-boundaries, the frozen source closure and the Linux native runtime.

The README contains exact commands, station/day scores, coverage and the separate storm declaration. Run only in the reserved one-CPU, 8 GiB research slot.

## Record history

- 2026-12-04 · Retrospective notebook entry from the existing experiment documents and receipts; no new preregistration or validation independence is asserted.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-gauge-initialization.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-gauge-initialization.json)
