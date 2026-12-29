# Can the previous tides indicate which source channels need a salt correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-travel-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Averaging salt influence along the previous tides helps Cygnus much more than Sunrise. Combining that estimate with the connected-channel estimate works better than following parcels alone.

## Question

With the current state, a full day of salt supply comes from paths the observed station does not constrain directly. Can previous tides identify where to apply the observation?

## Method

Build reverse hydraulic weights using only the two earlier 25-hour periods before issue. Average their influence at each transit cell by elapsed time and water volume. Use preissue Cygnus and Sunrise residuals only. Compare peak-normalized residence response, prelaunch section average, and a mixture with the earlier bounded graph response. Protect all other analysis stations. No access to future tide or velocity for the weights. Check network leakage and the effect of omitting each of the two instruments.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. At the two marsh stations require lower mean and non-increasing median relative errors across starts, week two and day 14 separately and no >5% station-window loss over matched support. Report both map alternatives and held values. Original point and release corrections stay in scope even if their global contribution is small. No calibration on verification time.

## Results

Two 25-hour periods before each launch identify cells supplying water to the gauges. Applying the correction along those paths alone brings mean error at the two marsh sites from 4,030.96 to 3,484.70 µS/cm. Cygnus alone gives 3,518.95 and Sunrise alone 3,997.33. Averaging within channels gives 3,397.69 but a short comparison loses 5.96% under stress.

An equal mix of path and channel-network weights brings the mean to 3,352.18. The average paired reduction is 12.54%, including 7.38% in week two and 5.79% on day 14. Eleven of twelve western comparisons improve. Five beat the last reading, up from four. The held reading averages 2,642.14.

The larger panel gives 433.09 µS/cm, 96 of 231 wins over holding and 113 of 220 on day 14. The five-site DSM2 comparison gives 607.35 against 616.17 and 12 wins out of 15. The five-day comparison gives 592.48 against 606.86 and 11 of 15. The maximum verification loss stays below 3.54%.

## Physics

An earlier parcel path identifies water likely to reach a sensor, but it misses some exchange and storage between routes. The connected estimate adds a constraint on the larger inventory.

## Prediction

Both approaches improve the initial analysis. Neither beats persistence on average. The extra gain over a network-only correction is unproven.

## Decision

Keep the combined path as a physically different comparison for further independent testing. Reject spreading the path signal across entire channels without another constraint.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-travel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-travel-20261229.json)
