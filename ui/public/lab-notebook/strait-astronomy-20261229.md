# What if the tide clock changes between years?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-astronomy-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Resolving more tidal lines and using the astronomical clock reduces the average 14-day level error at all seven sites.

## Question

Does astronomical modulation or the omitted high-frequency tide account for the shape gap against NOAA?

## Method

Fit independent local level harmonics on the same fixed 2022 observations. Compare the repository's 15 periodic constituents to the same 15 evaluated with explicit astronomical arguments and nodal factors from UTide 0.3.1. Next test a broad harmonic set automatically resolvable at Rayleigh separation 1 over this 362-day record, retaining only angular speeds between 9 and 150 degrees per hour. This omits non-tidal seasonal terms. Limit both sets to periods at least 2.5 hours at hourly sampling.

Two alternatives retain the broader set. A third adds the original slow pair Mf and MSf to that set to admit month-scale sea-level motion. The fourth updates the four principal groups on the past 59 days with quadrature columns drawn from the nodally adjusted tide, leaving higher-frequency constituents frozen. All four add the prior 72-hour mean residual. Refuse unresolved or ill-conditioned columns and report frequencies. Retain the annual and grouped baselines.

Calculate a separate fairness comparator adding NOAA’s own 72-hour historical mean miss to its published tide on exactly the same gauge and prior cutoff. This adjusted series is our diagnostic, never an NOAA product. No published prediction is a regressor or target of our candidate.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Require gains also versus the earlier grouped correction on full and second-week errors, and separately report fair wins against the adjusted published harmonic. No claim of superior tidal reconstruction unless the de-meaned tide shape improves at a majority of sites and overall versus the unadjusted published tide. Use the same locked sets for transfer.

## Results

Starting with the 15-term control, an astronomical clock alone changes 8.70 to 8.52 cm in development and 9.68 to 8.81 cm in the later year.

With 54 faster constituents, a fixed clock gives 7.91 and 8.33 cm. Astronomical modulation gives 7.69 and 7.32 cm. Restoring the two slower terms gives 7.26 and 7.04 cm.

The 56-term errors are 16.6% and 27.3% lower than the control. Centered errors improve from 7.28 to 5.47 cm and from 8.79 to 5.78 cm.

## Physics

A full earlier year can separate close tidal frequencies that a short recent record cannot. The astronomical phases change between years.

## Prediction

The simpler 56-line correction clears the checks at measured points. The production extension also contains weather, discharge and spatial fields that are absent here.

## Decision

Advance the 56-constituent method to a separate field replay. No change to live forecasts.

## Limitations

All observations are historical. Low-frequency level shifts can reverse a comparison even without better timing. The broader fit is possible at hourly gauges but the normal two-hour extension stores too few samples to support every frequency.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Advance the 56-constituent method to a separate field replay. No change to live forecasts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-astronomy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-astronomy-20261229.json)
