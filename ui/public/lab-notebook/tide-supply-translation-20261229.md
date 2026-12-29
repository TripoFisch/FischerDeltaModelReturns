# Can individual water parcels remember the salt front's shape?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-translation-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A trajectory with one tide of memory improved the August 2021 Bay Point lower signal, then missed the following August at both stations.

## Question

Instead of a vertical column, can the position and direction of water traveling past a fixed point explain the salt signal at each sensor?

## Method

Use the astronomical current fit to integrate the predicted movement of each sampled half. Remove the long-period displacement with symmetric 25-hour running means of the predicted path, using a purely generated clock beyond both edges. Estimate each sensor response as a bounded monotone relation between position and prior readings, since inland flow imports saltier water. Use a pooled adjacent violators solution across sorted observations. Test separate traces for incoming and outgoing flow and a shared mean trajectory.

Test an alternative with memory by comparing normalized current speed, prior 3-hour and 12-hour travel and per-half excursion to launch states. Require matches on four distinct prelaunch days. Add a separate saturation response with a finite mixing path using exponential forgetting on a single tide. Use a prelaunch-only level correction from the same signed change test as the earlier reservoir study. No future readings to determine the salt range.

## Measured

Compare both absolute sensor errors and signed lower-minus-upper contrast at common station dates. Gate transfer on consistent gains over both harmonic and persistence controls. Record support and adverse changes including salt inversions.

## Results

The single monotone path gave 2,594 µS/cm over six lower targets. Separate ebb and flood curves improved this to 2,559. Tidal memory with a local level shift reached 2,057, behind the earlier 1,722 supply trend.

At Bay Point memory plus the level shift yielded 1,057 versus 1,231 for astronomy in August 2021. In August 2022 it rose to 1,824 versus 1,628. At Van Sickle the corresponding loss was 2,191 versus 1,800.

The memory-based vertical contrast scored 1,347 versus the previous direct 1,219 over four supported cases. January Bay Point improved to 1,567 from the direct 1,649.

## Physics

Revisiting a channel position under a different flow direction does not imply identical salinity. Previous travel encodes some of this difference but cannot recover changing freshwater supply.

## Prediction

Useful winter behavior and a clear cross-year failure.

## Decision

Reject the trajectory as a general predictor. Preserve the direction and travel diagnostics.

## Limitations

This uses current at the meter as a proxy for the route of water. On a tidal river bank, secondary circulation and lateral entrainment may dominate. Monotonicity may fail near an exchanging marsh.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the trajectory as a general predictor. Preserve the direction and travel diagnostics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-translation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-translation-20261229.json)
