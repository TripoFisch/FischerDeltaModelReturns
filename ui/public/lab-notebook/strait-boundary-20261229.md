# Can the open coast set the tide at the Gate without a live Bay gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-boundary-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A Point Reyes anomaly improves the reconstructed tide at the Gate, but a coast-only anomaly misses much of the inland signal.

## Question

How well can Point Reyes alone supply the slow boundary anomaly for San Francisco and the inland tide stations?

## Method

Before seeing 2024 transfer errors, lock a separate boundary test. The 2022 harmonic coefficients at every level station retain the historic tide and site datum. Point Reyes alone supplies the last measured anomaly. Never read a contemporary inland level in the predictor. Retain six inland stations including the four shores without direct inputs. San Francisco is the Gate checkpoint, Martinez and Port Chicago are farther downstream in this tidal propagation test.

Use 15 stationary constituents plus the Point Reyes 72-hour offset as the matched control. Replace the astronomical basis at each site and on the coast by the predeclared 56-term nodally modulated fit. First add the Point Reyes 72-hour offset alone. Next fit the response of each station to this daily anomaly by a scalar slope on 2022 data only, averaging the concurrent degree of each 72-hour anomaly in complete calendar days. A third test keeps unit slope for the slow signal and adds the frozen damped local 25-hour pressure drift from Point Reyes only. Hold the astronomical wave itself fixed for this test.

Compare the boundary-driven method to the pre-existing local-gauge alternative, the published NOAA harmonic and the post-adjusted diagnostic. Raw anomalies are deviations from each station’s own mean lower low water and reconstructed tide. The method does not impose one gauge's datum on another. Count launches from coastal support only and repeat on the common local-availability subset.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Report percentile spread of Point Reyes versus Gate level residuals, local gain versus coast-only transfer, and the effect of omitting the Alameda station displaced across a pier. The coastal donor cannot count as a prediction win. The geographic boundary test is secondary and does not move the field solver.

## Results

At San Francisco, the 15-line coastal method gives 9.14 and 8.95 cm RMSE over 14 days. The 56-line calculation gives 8.05 and 6.33 cm. An old fitted slope gives 7.95 and 6.10 cm.

Across inland stations with common local support the coast-only 56-line method gives 10.25 versus 7.21 cm for local initialization in 2023. In 2024 the pair gives 7.29 and 7.12 cm. A damped coastal pulse yields 10.18 and 7.25 cm.

## Physics

Each site keeps its own historic tidal phase and datum. Sharing the recent coastal anomaly cannot reproduce all the river and wind effects farther inland.

## Prediction

The coast-only reconstruction may support a tide boundary during a local outage. It does not solve movement between the ocean and the estuary.

## Decision

Test the reconstructed Gate tide in the native hydraulic solver. Preserve local observations whenever available.

## Limitations

This measures the transfer of one open-coast anomaly onto fixed local tidal responses. It does not solve pressure in the estuary, nor does a historical station response validate every grid cell.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test the reconstructed Gate tide in the native hydraulic solver. Preserve local observations whenever available.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-boundary-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-boundary-20261229.json)
