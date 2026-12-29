# Why do the five-day wins disappear?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-routing-duration-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

After five days the altered salt routing changed the background more strongly than it improved tidal variations.

## Question

Changing the transport discretization raised the first-five-day QUAL win count, then failed the full-network check. Is the failure due to the time since restart, or to the tidal excursions themselves?

## Method

For the original six-case comparison, inspect signed changes, tidal-mean and anomaly error by 25-hour blocks and cumulative leads. Split west-east salt transport changes by flood and ebb using fixed measured times and the saved end-flow histories. Check the five matched sites and all high-loss stations. Repeat for the simple low-order and ordered trials. Preserve the same time mask and gauge quality screens. Report common-site dates and any near-ties. Do not select a switch time based on forecast lead.

## Measured

Descriptive attribution only. Use exact orthogonal mean and within-block squared-error partitions over common observations. Require reconstruction to rounding and never interpret a concentration change as a net load without direction and discharge.

## Results

At the five best matched sites, the flat and ordered variants increased mean individual error by 1.58% and 0.63% over the first five days and by 4.17% and 1.60% afterward. In the first period their absolute averages of 592.32 and 591.73 µS/cm were narrowly lower than 593.32. The complete periods gave 613.27 and 608.31 against 607.94.

After day five the changes in squared background error were about +32,291 and +15,633 (µS/cm)² against −31,123 and −19,686 within 25-hour blocks. Average squared error weights large errors differently from average relative RMSE. Westward-section landward transport changes had the same negative sign on all six starts after day five, with mixed seaward signs.

Of 233 whole comparisons, 26 and 19 were more than 5% worse. Mean relative RMSE grew 1.594% and 0.765%. The largest relative loss was Dutch Slough.

## Physics

A persistent change in water returning on flood can accumulate a background difference after several tidal cycles. Load direction alone cannot establish the true salinity of that water.

## Prediction

Early matched wins at some meters are insufficient evidence for a different advection scheme.

## Decision

Reject a lead-dependent switch. Use signed transport and the background budget together.

## Limitations

Integrated conductivity transport is a tracer proxy. It is not a weighed salt mass. Use end_loads.py CASE baseline flat ordered with the same hybrid extension and then split_error.py.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-routing-duration-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-routing-duration-20261229.json)
