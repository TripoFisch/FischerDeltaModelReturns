# Can a local water-level correction recover the missing coastal anomaly?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-pier-level-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A three-day fit recovered some differences between the calculated channel surface and the two local gauges.

## Question

Can a local water-level correction recover the missing coastal anomaly?

## Method

Use the extended control, measured strait with full travel lengths and each of its 1.6 and 4 m bank partitions from the deep-division study. Restrict hydraulic history to the last 72 hours ending one hour before launch, retaining no gauge with fewer than 58 unflagged observations in that interval. Tidal transients have at least 24 hours to settle after ramp and before the gauge window. Preserve the original hydraulic predictions at both stations.

The first correction applies a site’s mean observed minus hydraulic water level over the preceding 72 hours. The second retains only the common anomaly of the two stations, leaving the forecast head difference unchanged. The third allows a gain and a term proportional to surface rise rate alongside the mean. This approximates small amplitude and travel-time differences between the channel and the pier. Use normalized least squares without target data, one site at a time. Do not feed any station residual into discharge or continuity.

## Measured

Repeat the two-station and nominal 48-hour archived comparisons on the same support as the deep-division experiment. Require gains over the unadjusted parent and report the local tide as an independent comparator. Check the additional value of the rate term over mean correction alone. Report both absolute and centered RMSE, signed bias and head difference. Never call a measurement correction a hydraulic improvement.

Retain the original 12 seasonal launches plus the 13 shifted GEFS starts, no overlapping 14-day targets. Keep DWR hourly Freeport and Vernalis flows under a fixed PST interpretation and the same checks as the separate archive comparison. Require exact UTC overlap, a common valid 90% of each target band for stage, no clipping or interpolating observed records, at least four usable launches per year and one decision per year. Keep original and shifted calendar summaries. Every comparison on previously viewed years is developmental.

Compute absolute and centered RMSE, MAE and signed bias for both stations. Derive matched head difference on NAVD88, positive from Martinez to Port Chicago. Require 1% station-mean gain over the designated parent on all 14 days and week two, no increase in the first 48 hours or day 14, no 5% station or band increase and a full-period gain with each launch removed. Reject a transferred improvement if any arm fails hydraulically. Keep non-matching cases visible. Compare to each independently reconstructed local 56-line tide and the published harmonic, with no absolute rival claim where support differs.

## Results

On the deeper route the raw 14-day errors of 12.04 and 11.64 cm became 10.92 and 9.72 cm with station offsets. Adding gain and rise rate gave 10.76 and 9.34 cm. A shared offset gave 10.96 and 9.78 cm.

The deeper fit missed the station-level rule in one earlier band with a 5.03% regression relative to station offsets. The 1.6 m version cleared the corresponding checks.

With weather, the 1.6 m fit gave 10.26 and 8.93 cm. Local tide fits gave 8.39 and 7.23 cm. On the December shape test the deeper fit gave 9.87 cm against 7.70 cm in SFBOFS.

## Physics

Prior rise rates can capture a phase difference at a gauge. The fitted level changes do not enter discharge or continuity.

## Prediction

Recent gauge history helps the local output. The simpler station tide retained the better seasonal score.

## Decision

Keep the measurement correction separate from hydraulic changes and retain the local tide as the stronger level benchmark.

## Limitations

A local pier can see a jet or eddy far from the section center. The barotropic solver has no vertical coordinate at a current meter. A three-day observation operator cannot remove limitations of the physical network.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the measurement correction separate from hydraulic changes and retain the local tide as the stronger level benchmark.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-pier-level-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-pier-level-20261229.json)
