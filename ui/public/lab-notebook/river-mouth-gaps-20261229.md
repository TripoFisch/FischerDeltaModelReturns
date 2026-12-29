# Will a direct time shift remain useful if readings disappear near a turn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-gaps-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Fitting only the available pairs kept the direct time shift useful even when the instrument missed part of every day.

## Question

Loss at low or high speed can bias fit differently from losing a fixed three-hour block each day.

## Method

Use the original local response on complete 72-hour windows and the paired-level projection when the complete 25-hour filter fails. Apply a literal lag with original yield and a second option removing a linear trend. Test the earlier scenarios and extra masks on prelaunch series only. Drop lowest and highest absolute quartiles in turn, a shifted recurring block, the last 12 hours, and pseudorandom quarter of the observations seeded by timestamp. Retain the raw solver if the sparse rule has too little data. No imputation.

## Measured

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water. Also require no nominal full-record loss over 5% against literal displacement and show all losses relative to the original short-phase estimate. Do not count the perturbations as independent measurements.

## Results

Across 24 traces, recurring three-hour gaps raised the earlier error to 265.82. The paired-level fallback gave 106.62 and the paired linear trend gave 106.58. Moving the missing block gave 105.75 and 105.73.

Removing a random quarter of the readings gave 104.91 for the level fallback. Removing the quarter nearest slack gave 105.50 and removing the strongest quarter gave 119.84. Without the last twelve hours the same method scored 106.28.

The full-data result remained 105.67. Errors relative to unadjusted flow still rose by up to 50.17% in timing or other challenges.

## Physics

The level fit needs no invented sensor values. Omitting peak currents is harder to handle than scattered omissions.

## Prediction

The fallback recovered the large outage loss on average but did not restore confidence under ambiguous timestamps.

## Decision

Keep sparse support and its explicit fallback as a diagnostic. Do not install an unconditional time shift.

## Limitations

Flow errors in m³/s. A turn is matched once with a same-direction crossing no more than 90 minutes away. Time errors average matched events only. Earlier three-day windows and the six known replay dates remain separate. The tests use local short histories and a full simulated water trace, and do not constrain individual junctions. No measured future flow enters the fit.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-gaps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-gaps-20261229.json)
