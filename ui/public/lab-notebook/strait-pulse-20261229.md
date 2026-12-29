# Can recent weather help the first tide without hurting the second week?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-pulse-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A brief projection of recent water-level drift reduces first-two-day error. Little of the benefit reaches week two.

## Question

Does an anomaly that relaxes back to the three-day level avoid the new monthly baseline’s long-range harm?

## Method

The previous monthly background harmed the full run, but the last lunar day improved the first two days. Replace that background by the three-day baseline. Apply changes to the 59-day grouped tide and, separately, to the upcoming broad nodal tide excluding seasonal terms. No weather report or future tide reading is supplied.

Try the latest 25-hour mean residual departure from its 72-hour background decaying over 36 hours. Test the same split into an offshore 36-hour median component and a 12-hour local component as before. A second alternative uses the average derivative over the latest two complete 25-hour means and integrates it forward with 12-hour exponential decay, damping the entire anomaly back to background over 36 hours.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

These corrections target hours 1–48 only. To keep a short-range correction also require at least 1% improvement in that band versus its own no-pulse basis in both years, no increase above 0.1% overall or second week, no site above 5% degradation, and a short-range win on spaced launches. Report the full-run gate separately.

## Results

For the grouped basis the projected slope reduces first-48-hour error from 7.41 to 7.03 cm and from 8.84 to 8.49 cm. A short local offset or a coast-wide offset gives similar, slightly smaller gains.

On the broader 54-line tide the projected slope lowers the same errors from 6.37 to 5.77 cm and from 6.70 to 6.19 cm. Its second-week results round to the same 7.90 and 7.29 cm as the parent.

Each of the three pulses clears the separate short-range checks on both starting bases in both years.

## Physics

A local pulse can describe the recent slope of a residual. It has no independent information about a later pressure system.

## Prediction

The pulse gives a useful short-range signal. The improvement against each parent is insufficient across the full range of leads.

## Decision

Continue the short-term comparison on the 56-line method. Leave the two-week background unchanged.

## Limitations

A gauge residual includes runoff, setup and tide prediction error. It cannot uniquely identify weather.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Continue the short-term comparison on the 56-line method. Leave the two-week background unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-pulse-20261229.json)
