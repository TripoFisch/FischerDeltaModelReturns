# Consistent salinity warmup exposes larger background errors

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-consistent-warmup.html) · Delta salinity · 2026-12-04 · completed

Carrying kappa throughout warmup is numerically consistent, but worsened the free background in all four reused cases. Initialization still helped that background; against the earlier initialized kappa treatment, absolute error improved in two cases and worsened in two, while relative error worsened everywhere.

## Question

Does carrying the same constituent through historical warmup, transfer and initialization improve the fixed comparisons without changing chemistry or analysis parameters?

## Method

Start from actual QUAL initialization on August 4, 2026 at 08:00 UTC with zero EC, carry kappa on archived HYDRO until seven days before each origin, conservatively transfer to the expanded grid and warm on own water.

Use the original empirical conversion and analysis settings unchanged. The observation operator interpolates kappa, then converts to EC; each reading is converted before the 25-hour EC mean.

The heuristic analysis remains in EC coordinates. Record its actual kappa inventory increment separately from the EC-equivalent change; do not reinterpret EC noise as kappa noise.

All four windows, including October 18, were already used. This notebook is a retrospective description of the existing fixed plan and results.

## Measured

Six branches on identical station/day masks, all eight withheld stations, daily absolute/relative and quarter-hour errors.

Historical/own-water/forecast inventories, transfer residuals, actual analysis additions, origin and reference parity, and ground wetness.

## Results

Free-forecast daily MAE worsened from 511.422 to 531.215 uS/cm in the storm, 868.617 to 979.861 in October 3, 668.037 to 791.941 in November 2, and 604.836 to 693.041 in October 18, compared with converting kappa only at origin.

Initialized absolute MAE changed from 509.401 to 501.738, 638.851 to 642.191, 574.733 to 585.838, and 559.981 to 557.825 uS/cm. Relative error worsened in all four corresponding comparisons.

Against original initialized EC, Port Chicago improved in every case, but Middle River and Emmaton worsened in every case. Existing regional compensating errors were not identified uniquely.

All physical and parity gates passed. Largest normalized residuals were 5.47e-10 for archived warmup, 2.41e-8 for own-water warmup including analysis, and 1.70e-9 for the independent forecast ledger.

An independent reconstruction checked 49,056 scalar metrics over 446 accepted station-days with a largest difference of 1.14e-13. All six branches shared masks and all 28 retained reference arrays matched exactly.

## Physics

Constituent, transfer and observation coordinates are consistent and inventory additions are explicit. This removes a numerical inconsistency but does not validate the empirical chemistry, geometry or physical salt sources.

## Prediction

The more consistent free background is worse in every tested window. These scores do not support a default constituent/initialization change or operational 14-day superiority.

## Decision

Keep the consistent research path, but diagnose source chemistry, coastal boundaries, spatial transport and initial-state memory before adding parameters or calibrating away the regressions.

## Limitations

Historical warmup uses archived HYDRO, not own hydraulics throughout the season.

Latest-revised gauges and known mixed-provenance forcing; all cases reused. No untouched validation claim.

All 3,099 modeled ground cells remained dry. Zero ground inventory does not validate flooded-cell salinity.

Conductance inventories are proxies, not kilograms of salt. Original EC-calibrated dispersion and depth averaging remain.

## Reproduction

Use consistent_suite.py with consistent_plan.json, the frozen input closure and the previous fixed kappa references.

Six native fixtures preceded the suite. The four cases used 1,321.822 CPU seconds, about 22 minutes elapsed and 1.20 GB peak memory within one CPU/8 GiB.

## Record history

- 2026-12-04 · Retrospective notebook write-up of the completed fixed comparison; the existing plan's chronology is preserved rather than newly asserted.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-consistent-warmup.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-consistent-warmup.json)
