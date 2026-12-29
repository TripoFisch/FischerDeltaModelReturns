# Do shallow banks carry water through the strait or return it slowly?

At equal reach storage, does separating the wide shallow water from the deeper current improve the tide inland?

## Design

Keep the C100C control and the new 56-constituent incoming tide. Partition the top width at each level into its width below the −1.6 m break and a surplus width beginning at that level, retaining the original full area at every level. Preserve the total wetted perimeter at common stage and use the original Manning coefficient for each part. Require a geometry identity at all section breakpoints. No new marsh inventory.

First connect the excess area on the Grizzly and Honker reaches as independent longitudinal channels in parallel. Two alternatives convey no continuous through-current in that surplus area by attaching half-length, closed-end arms to opposite ends, or extend the continuous separation to the San Pablo reach as well. Simulate separate velocities with the native solver. Check for drying of the new side channels, compare pressure timing and keep incomplete runs visible. These partitions test effective geometry and do not assert that an unseen straight canal exists.

## Evidence and decision

Use the same six fixed starts in each year as the weather panel, April 2, May 8, June 13, July 19, August 24, September 29 at 09 UTC. Also use the ten previously scored matched SFBOFS cycles in December 2024 for a separate first-48-hour shape comparison at Port Chicago. Those launches overlap and are already development evidence. No fresh transfer claim.

Force the two river branches with the last 25 hours of measured discharge ending an hour before issue, held throughout. Use public USGS continuous 00060 at Freeport 11447650 and Vernalis 11303500, require at least 20 distinct UTC hourly bins in each and a unique series per clock. Additional Yolo, lateral inflow, exports and wind are outside this isolated test. Reject nonfinite or nonpositive averages, no clipping. No later stage or flow. Use 96 hours of tidal spinup and 336 forecast hours for the seasonal panel. Check the end-of-step time against the imposed stage and the solver at 7.5 minutes against 15 minutes. Require finite stages, continuity at all free nodes within 0.01 m³/s, positive depth and no unresolved convergence. Report any lost support.

Score exact hourly stages at Port Chicago on the local MLLW datum, converting the local benchmark through NAVD88. Require 90% measured targets in each historical band, or 40 of 48 hours on the external panel. Retain common launch counts, RMSE, MAE, bias, within-launch centered error, M2 amplitude ratio and signed phase lag at the original native clock. Compare the previous annual 15-term boundary and the new fixed 56-term boundary, both with the same Point Reyes correction. Keep the published harmonic and the observed local-gauge 56-line reconstruction separate. Require an improvement of at least 1% in full-record absolute and centered RMSE in both years, no week-two or day-14 increase over 5%, no dependence on one launch for the full-period gain, and no sign reversal with half time step. A failure to beat the simpler local-gauge reconstruction limits any use to mechanism evidence. Do not select a geometry or change production from these previously seen windows.

Each partition must independently beat its corresponding single-section 56-term run. If a one-way test is not supported, leave the original partition unchanged. Report hydraulic benchmark size relative to the simpler station-level fit and signed lead or lag.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The geographic review supports wide basins adjacent to a channel. Their exchange widths and residence times are uncertain. An equivalent-storage partition does not identify a surveyed sill height or actual current path.
