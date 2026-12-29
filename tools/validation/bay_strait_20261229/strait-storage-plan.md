# Do the mapped flats distort the astronomical tide?

Does the amount of shallow water that can flood change the phase or shape of local tides?

## Design

Use each station’s MLLW to NAVD88 offset and the mapped tidal storage levels and volumes in sf-bay-delta/marsh_storage.json, aggregated by the NOAA station used to build each pool. Exclude pools attached to other gauges. Verify monotonicity and bounded interpolation. Use the registered annual fit and 59-day grouped phase model plus the unmodified 72-hour offset as the reference. Draw the measured shore plan in projected coordinates.

Try a reversible level effect proportional to local predicted stored water. Fit its one coefficient against the previous 59 days after projecting away existing tidal columns. The first alternative uses a centered one-hour estimate of the filling rate, evaluated entirely on the predicted level curve. The second separates filling and emptying rates and adds the volume term. Use the same projection and fit a separate response for each gauge. No mapped storage or no independent signal means zero correction. Remove the recent mean of the correction to preserve common stage setup. These operators estimate how the shape of the tide responds to storage, without inventing or draining volume in the transport solver.

## Evidence and decision

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Each storage alternative must also beat its grouped no-storage reference by those thresholds. Document which areas are actually represented. The published geometry postdates the measurements and makes this a historical geographic sensitivity.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The DEM and mapped mouths describe a static inventory. A fitted response is a test of a mechanism, not a measured flow or a verified historical shoreline.
