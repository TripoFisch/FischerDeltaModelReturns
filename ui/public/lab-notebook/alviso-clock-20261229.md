# How reliable is the meter support at the A8 mouth?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-clock-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Both thermometers supported reserved-year tests. The feeder conductance series supported only one of the two July issues.

## Question

Can a public 15-minute agency record support a head, transport or water-quality comparison after accounting for sensor clocks, flags and gaps?

## Method

Use only the local USGS station archive just registered. For both July–August windows verify series identity, coordinates, unit and timezone on each record. Inventory time offsets without looking at 2017 magnitudes before the model freeze. Treat a missing discharge parameter as unavailable. Do not convert specific conductance to salinity unless independently established. Treat concentration, depth and elevation as distinct variables.

Use unique, approved, unqualified records within 90 s of their nominal 15 minute UTC bins. Prefer exact timestamps for sensitivity checks, retain the raw offset distribution and report nearby alternative support within half a sample (450 s) separately. Track conflicting or repeated times. Keep flagged estimates and provisional readings in an inclusive sensitivity. No interpolation. Count the longest unsupported interval in each 14 day block.

To test sensitivity to isolated instrument faults, flag readings at least six robust scales away from the midpoint of their two valid neighbors if those neighbors agree within two scales. Estimate a common scale for each variable and site from first-period second differences and the implied source resolution. Require a minimum scale of one source reporting increment. Repeat after excluding the flags on the same model comparisons. Preserve all unflagged and flagged counts. Large but persistent changes are not suspect by that rule.

## Measured

Require at least 80% approved clean coverage in the relevant 14-day interval for primary scoring. A sampled clock outside tolerance, a second unidentifiable time series, a conflicting unit or no supported flow excludes that comparison. Report only the weaker use when primary support is missing.

## Results

USGS returned a unique approved time series per available variable and site. Timestamps were on the quarter hour in 2016 and 16 to 53 seconds after it in 2017. The wider time tolerance added no primary readings.

Temperature had 5,285 valid targets over four held-out combinations. The feeder conductance case had 1,101 targets and no values during its final two days. Later measurements are missing from the July 29 launch and its latest prelaunch sample was over 57 hours old.

The isolated-spike check removed no temperature samples and two conductance targets. Their removal is a sensitivity test. They remain in the primary evidence.

## Physics

The clock tests support quarter-hour comparisons. They say little about systematic sensor response or cleaned historical publication delays.

## Prediction

No gate flux or head could be scored. Keep the meter support, bias and uncertainty questions distinct.

## Decision

Use the nominal bins alongside actual seconds and carry the gaps through all scoring.

## Limitations

A flagged isolated jump may be real. Neither the filter nor variations in the sampling clock estimate field precision or correct a physical discharge rating. No record is modified.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the nominal bins alongside actual seconds and carry the gaps through all scoring.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-clock-20261229.json)
