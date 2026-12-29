# Do shallow banks carry water through the strait or return it slowly?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-flats-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The shallow-bank experiment helped at Port Chicago only after it included San Pablo Bay.

## Question

At equal reach storage, does separating the wide shallow water from the deeper current improve the tide inland?

## Method

Keep the C100C control and the new 56-constituent incoming tide. Partition the top width at each level into its width below the −1.6 m break and a surplus width beginning at that level, retaining the original full area at every level. Preserve the total wetted perimeter at common stage and use the original Manning coefficient for each part. Require a geometry identity at all section breakpoints. No new marsh inventory.

First connect the excess area on the Grizzly and Honker reaches as independent longitudinal channels in parallel. Two alternatives convey no continuous through-current in that surplus area by attaching half-length, closed-end arms to opposite ends, or extend the continuous separation to the San Pablo reach as well. Simulate separate velocities with the native solver. Check for drying of the new side channels, compare pressure timing and keep incomplete runs visible. These partitions test effective geometry and do not assert that an unseen straight canal exists.

## Measured

Use the same six fixed starts in each year as the weather panel, April 2, May 8, June 13, July 19, August 24, September 29 at 09 UTC. Also use the ten previously scored matched SFBOFS cycles in December 2024 for a separate first-48-hour shape comparison at Port Chicago. Those launches overlap and are already development evidence. No fresh transfer claim.

Force the two river branches with the last 25 hours of measured discharge ending an hour before issue, held throughout. Use public USGS continuous 00060 at Freeport 11447650 and Vernalis 11303500, require at least 20 distinct UTC hourly bins in each and a unique series per clock. Additional Yolo, lateral inflow, exports and wind are outside this isolated test. Reject nonfinite or nonpositive averages, no clipping. No later stage or flow. Use 96 hours of tidal spinup and 336 forecast hours for the seasonal panel. Check the end-of-step time against the imposed stage and the solver at 7.5 minutes against 15 minutes. Require finite stages, continuity at all free nodes within 0.01 m³/s, positive depth and no unresolved convergence. Report any lost support.

Score exact hourly stages at Port Chicago on the local MLLW datum, converting the local benchmark through NAVD88. Require 90% measured targets in each historical band, or 40 of 48 hours on the external panel. Retain common launch counts, RMSE, MAE, bias, within-launch centered error, M2 amplitude ratio and signed phase lag at the original native clock. Compare the previous annual 15-term boundary and the new fixed 56-term boundary, both with the same Point Reyes correction. Keep the published harmonic and the observed local-gauge 56-line reconstruction separate. Require an improvement of at least 1% in full-record absolute and centered RMSE in both years, no week-two or day-14 increase over 5%, no dependence on one launch for the full-period gain, and no sign reversal with half time step. A failure to beat the simpler local-gauge reconstruction limits any use to mechanism evidence. Do not select a geometry or change production from these previously seen windows.

Each partition must independently beat its corresponding single-section 56-term run. If a one-way test is not supported, leave the original partition unchanged. Report hydraulic benchmark size relative to the simpler station-level fit and signed lead or lag.

## Results

On the federal subset in 2023 the 14-day error dropped from 16.87 to 13.93 cm. On California flows the same change gave 17.15 to 14.07 cm in 2023 and 15.47 to 14.60 cm in 2024.

Open banks restricted to two eastern reaches and closed side arms both failed the two-year test. The San Pablo extension passed the time-step, wetness, continuity and one-start deletion checks.

On nine eligible December tide comparisons the 48-hour shape error was 14.30 cm here and 8.03 cm in the archived NOAA Bay forecast.

## Physics

At a common water level, the partition preserves the original wetted perimeter, width and area. Separate velocities can change momentum without adding water storage.

## Prediction

The modeled tide gained strength, yet the seasonal amplitude remained near three quarters of what the station measured.

## Decision

Use the extended shallow banks as a hydraulic comparison for surveyed profiles. Keep site forecasts and the production solver unchanged.

## Limitations

The geographic review supports wide basins adjacent to a channel. Their exchange widths and residence times are uncertain. An equivalent-storage partition does not identify a surveyed sill height or actual current path.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the extended shallow banks as a hydraulic comparison for surveyed profiles. Keep site forecasts and the production solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-flats-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-flats-20261229.json)
