# Can a better astronomical tide carry the short weather pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-synthesis-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Short-range drift helps the first two days of the stronger tide calculation. Its full-horizon gain does not transfer reliably.

## Question

Does the combination of slow astronomical tides, local tidal timing and weather damping improve on the strongest individual development result?

## Method

Use the new 56-line nodally modulated tide with Mf and MSf as the parent. Add separate four-group residual adjustment, then the already registered 25-hour weather drift alone, then both. A fourth candidate uses the four-group adjustment and just the damped latest 25-hour offset without the slope. All methods retain the 72-hour mean setup. Replay both calendar years with no re-selection on transfer.

Prespecify the unmodified 56-line astronomical candidate as the primary transfer result. Treat extensions as secondary. Score against the control, the parent, published harmonic and equal-offset NOAA diagnostic, tracking tide shape independently. If the combined candidates fall short retain the simpler parent for follow-up only if it passes.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

A combined recommendation additionally requires improvement above the parent by the same thresholds. No production recommendation from gauge data alone. Audit sensitivity to target pairs and storm influence by deleting one gauge at a time and each launch in the spaced subset. Report ranges for the parent’s paired gains.

## Results

Combining tidal groups and drift with 56 lines moves the first 48 hours from 6.08 to 5.37 cm in 2023 and 6.29 to 5.84 cm in 2024.

The 2024 14-day error changes from 7.04 to 7.03 cm, while week two rises from 7.14 to 7.19 cm. A damped pulse instead of slope gives 7.02 cm overall. Drift alone gives 7.00 cm.

## Physics

The recent residual can include a short pressure event and tidal amplitude mismatch. This approach cannot distinguish the two.

## Prediction

The full-run acceptance test fails against the simpler annual astronomical tide.

## Decision

Keep the primary 56-line fit. Use dated weather fields for the separate pressure experiment.

## Limitations

Methods were selected after seeing development results and can fail elsewhere. Revisiting 2024 after the transfer invalidates any new independent validation claim.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the primary 56-line fit. Use dated weather fields for the separate pressure experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-synthesis-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-synthesis-20261229.json)
