# Can a short record correct tidal timing without discarding the annual tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-carrier-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Grouping tidal constituents by frequency improves the simpler fit slightly in both years.

## Question

Can the old tide be retained while allowing the phase and range of a few tidal families to evolve?

## Method

Every arm uses the unchanged 15-constituent design in fdmr_plugins.fvcom.extend for its 2022 reference. Use its resolvable order at hourly spacing to fit independent short-record deviations. Remove the running mean before adding deviations and center them on their own recent 72-hour average so their mean is handled identically.

First test a second fit to the residual over the previous 59 days. Estimate sine and cosine departures separately for every constituent resolved in that period. Alternative one limits variation to a gain and quadrature movement of each group of the fitted 2022 carriers. The four groups are periods near one day, half a day, eight hours and six hours. Additional long-period terms stay frozen. Share these changes across each frequency family to preserve close constituents that 59 days cannot separate. Alternative two uses the group method separately in each of two consecutive 29.5-day windows and averages their predictions, damping sensitivity to a single unusual fortnight. Each group fit includes a constant but never extrapolates a trend.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

## Results

Station-mean 14-day RMSE falls from 8.70 to 8.52 cm in 2023 and 9.68 to 9.46 cm in 2024. Splitting the recent record in half gives almost the same result.

Refitting every resolvable constituent separately on 59 days gives 8.73 and 9.18 cm, missing the development target.

## Physics

An amplitude and phase adjustment shared across a group needs fewer parameters than refitting many close tidal lines.

## Prediction

Both grouped variants clear the checks against the original fit. They leave larger errors than the annual astronomical method.

## Decision

Keep grouped corrections as diagnostic comparisons. Prioritize the annual astronomical fit.

## Limitations

Short records confound sea-level change and waves of similar frequency. All movement parameters must come from the period ending before issue.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep grouped corrections as diagnostic comparisons. Prioritize the annual astronomical fit.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-carrier-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-carrier-20261229.json)
