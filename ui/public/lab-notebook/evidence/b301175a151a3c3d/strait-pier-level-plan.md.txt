# Can a local water-level correction recover the missing coastal anomaly?

Can a local water-level correction recover the missing coastal anomaly?

## Design

Use the extended control, measured strait with full travel lengths and each of its 1.6 and 4 m bank partitions from the deep-division study. Restrict hydraulic history to the last 72 hours ending one hour before launch, retaining no gauge with fewer than 58 unflagged observations in that interval. Tidal transients have at least 24 hours to settle after ramp and before the gauge window. Preserve the original hydraulic predictions at both stations.

The first correction applies a site’s mean observed minus hydraulic water level over the preceding 72 hours. The second retains only the common anomaly of the two stations, leaving the forecast head difference unchanged. The third allows a gain and a term proportional to surface rise rate alongside the mean. This approximates small amplitude and travel-time differences between the channel and the pier. Use normalized least squares without target data, one site at a time. Do not feed any station residual into discharge or continuity.

## Evidence and decision

Repeat the two-station and nominal 48-hour archived comparisons on the same support as the deep-division experiment. Require gains over the unadjusted parent and report the local tide as an independent comparator. Check the additional value of the rate term over mean correction alone. Report both absolute and centered RMSE, signed bias and head difference. Never call a measurement correction a hydraulic improvement.

Retain the original 12 seasonal launches plus the 13 shifted GEFS starts, no overlapping 14-day targets. Keep DWR hourly Freeport and Vernalis flows under a fixed PST interpretation and the same checks as the separate archive comparison. Require exact UTC overlap, a common valid 90% of each target band for stage, no clipping or interpolating observed records, at least four usable launches per year and one decision per year. Keep original and shifted calendar summaries. Every comparison on previously viewed years is developmental.

Compute absolute and centered RMSE, MAE and signed bias for both stations. Derive matched head difference on NAVD88, positive from Martinez to Port Chicago. Require 1% station-mean gain over the designated parent on all 14 days and week two, no increase in the first 48 hours or day 14, no 5% station or band increase and a full-period gain with each launch removed. Reject a transferred improvement if any arm fails hydraulically. Keep non-matching cases visible. Compare to each independently reconstructed local 56-line tide and the published harmonic, with no absolute rival claim where support differs.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

A local pier can see a jet or eddy far from the section center. The barotropic solver has no vertical coordinate at a current meter. A three-day observation operator cannot remove limitations of the physical network.
