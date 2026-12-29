# Can the open coast set the tide at the Gate without a live Bay gauge?

How well can Point Reyes alone supply the slow boundary anomaly for San Francisco and the inland tide stations?

## Design

Before seeing 2024 transfer errors, lock a separate boundary test. The 2022 harmonic coefficients at every level station retain the historic tide and site datum. Point Reyes alone supplies the last measured anomaly. Never read a contemporary inland level in the predictor. Retain six inland stations including the four shores without direct inputs. San Francisco is the Gate checkpoint, Martinez and Port Chicago are farther downstream in this tidal propagation test.

Use 15 stationary constituents plus the Point Reyes 72-hour offset as the matched control. Replace the astronomical basis at each site and on the coast by the predeclared 56-term nodally modulated fit. First add the Point Reyes 72-hour offset alone. Next fit the response of each station to this daily anomaly by a scalar slope on 2022 data only, averaging the concurrent degree of each 72-hour anomaly in complete calendar days. A third test keeps unit slope for the slow signal and adds the frozen damped local 25-hour pressure drift from Point Reyes only. Hold the astronomical wave itself fixed for this test.

Compare the boundary-driven method to the pre-existing local-gauge alternative, the published NOAA harmonic and the post-adjusted diagnostic. Raw anomalies are deviations from each station’s own mean lower low water and reconstructed tide. The method does not impose one gauge's datum on another. Count launches from coastal support only and repeat on the common local-availability subset.

## Evidence and decision

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Report percentile spread of Point Reyes versus Gate level residuals, local gain versus coast-only transfer, and the effect of omitting the Alameda station displaced across a pier. The coastal donor cannot count as a prediction win. The geographic boundary test is secondary and does not move the field solver.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

This measures the transfer of one open-coast anomaly onto fixed local tidal responses. It does not solve pressure in the estuary, nor does a historical station response validate every grid cell.
