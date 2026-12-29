# What if the tide clock changes between years?

Does astronomical modulation or the omitted high-frequency tide account for the shape gap against NOAA?

## Design

Fit independent local level harmonics on the same fixed 2022 observations. Compare the repository's 15 periodic constituents to the same 15 evaluated with explicit astronomical arguments and nodal factors from UTide 0.3.1. Next test a broad harmonic set automatically resolvable at Rayleigh separation 1 over this 362-day record, retaining only angular speeds between 9 and 150 degrees per hour. This omits non-tidal seasonal terms. Limit both sets to periods at least 2.5 hours at hourly sampling.

Two alternatives retain the broader set. A third adds the original slow pair Mf and MSf to that set to admit month-scale sea-level motion. The fourth updates the four principal groups on the past 59 days with quadrature columns drawn from the nodally adjusted tide, leaving higher-frequency constituents frozen. All four add the prior 72-hour mean residual. Refuse unresolved or ill-conditioned columns and report frequencies. Retain the annual and grouped baselines.

Calculate a separate fairness comparator adding NOAA’s own 72-hour historical mean miss to its published tide on exactly the same gauge and prior cutoff. This adjusted series is our diagnostic, never an NOAA product. No published prediction is a regressor or target of our candidate.

## Evidence and decision

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Require gains also versus the earlier grouped correction on full and second-week errors, and separately report fair wins against the adjusted published harmonic. No claim of superior tidal reconstruction unless the de-meaned tide shape improves at a majority of sites and overall versus the unadjusted published tide. Use the same locked sets for transfer.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

All observations are historical. Low-frequency level shifts can reverse a comparison even without better timing. The broader fit is possible at hourly gauges but the normal two-hour extension stores too few samples to support every frequency.
