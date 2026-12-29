# Should a vertical salt contrast travel with the water through Port Chicago?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-parcel-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Following the vertical contrast with the water makes little difference at Port Chicago. The extra shear moves part of the error to Mallard Island, Collinsville and Antioch.

## Question

The earlier layer test left the vertical contrast in place while the underlying salt moved. Does moving the contrast conserve salt and improve the transect under reversing tides?

## Method

Retain the previous two-layer pressure, shear, return and mixing step. Transport only the equal and opposite concentration anomalies before that step on the exact linear interpolation of channel end flows at interior faces. Subcycle donor-cell export below 80% of available volume. Test full mixing at junctions and partial passage via the resolved channel junctions, diluting any unmatched inflow with zero contrast. Compare full shear with both exchanges, and the opposed-only variant with passage. Reuse the dated no-shear and fixed-cell controls. Check a uniform channel with analytic pulse movement, changing volumes, a split and reversal. Score all stations while changing only the previous route.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Require normalized anomalous mass accounting below 1e-12, allowing explicitly counted mixing or export at the boundary. Require no added mean from the anomaly transfer, including at junctions.

## Results

In all six starts the passing-layer variant reduced Port Chicago conductivity error, from 2,458.06 to 2,434.03 µS/cm on average. Leaving the contrast at fixed cells already gave 2,433.82. Fully mixing at each junction gave 2,434.07. Limiting the exchange to opposing motion gave 2,456.56.

Across 233 full station periods the passing variant raised average error from 433.93 to 434.27 µS/cm. The mean relative loss was 0.082% overall and 0.113% in week two. At Mallard Island, Collinsville and Antioch errors rose by 8.27, 8.90 and 8.92 µS/cm. All three new variants raised mean relative error. No station-window lost more than 5%.

The passing variant won 15 of 21 full and first-five-day DSM2 comparisons versus 14 originally. The better located subset stayed at 10 of 15, dropping to 9 in week two. Full-period mean matched errors were 851.20 versus DSM2 at 859.41. Wins against holding steady stayed at 96 of 231 overall and 23 of 48 on gauges excluded from initialization.

Across 18 replays the largest relative anomaly balance error was 8.71e−16. Mean salt closure stayed below 4e−17 and transport residual below 4.47e−8. The largest volume discrepancy relative to a starting cell volume was 1.20e−7. The split, pulse, changing storage and reverse tests passed. No contrast clipping occurred.

## Physics

The extra transport conserves the mean. The treatment of a junction makes a smaller difference than turning the shear on or off.

## Prediction

The small Port Chicago improvement belongs mainly to the shear step. A win on an uncertain gauge match cannot outweigh the regional regressions.

## Decision

Reject the current route change. Keep the conservative transport for a separate test of the mixing law.

## Limitations

These layers assume equal thickness and complete mixing of any unmatched incoming water. No sensor was moved to improve a score. The separate mapped Port Chicago comparison still misses by 3,576 µS/cm.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-parcel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-parcel-20261229.json)
