# Is the Yolo deficit already in the reach before the flood arrives?

Registered 31 December 2026 UTC after the development comparison of five geometries and before assessing these changes. The later archive is still closed.

## Hypothesis

Subtracting the two station medians at the same clock time mixes changes in stored water with a real gain or loss. During a recession the downstream gauge can still be seeing an earlier flood. Try comparing its last 24 hours with what was actually moving through the reach. Then test whether nearby land contributes a separate, earlier pulse. The USGS monitoring-location records give drainage areas of 964 and 1,139 square miles. The additional area is about 18.2 percent of the upstream catchment. This is a scale for an equal-runoff hypothesis, not a measured inflow. Local rain, irrigation diversions and seepage can all violate it. See the [Yolo County flood summary](https://www.yolocounty.gov/home/showpublisheddocument/4497/635289380535200000#page=14) and [Yolo subbasin description](https://www.yologroundwater.org/files/3b674b17a/2.0%2BBasin%2BSetting%2B_March%2B2021_Public%2BDraft.pdf#page=110).

## Selection and methods

Use the earlier 20 hourly events and native subset from cache_archive_20261231, and the four earlier published passage events, unchanged. Do not inspect the 2020–25 archive. The fixed shift, held level, one-store, two-store and unadjusted survey geometry calculations remain intact. Use the two-store and the slow-shelf routes as hosts for the alternative water accounts. Keep the surveyed shelf at 32 cells and check the 16- and 64-cell versions. Each host supplies an outlet calculation R without a base adjustment, using the same 48-hour preparation as before. Let D be measured downstream discharge before the upstream trigger, U upstream inflow, H = D minus R for the preceding 24 hours and a the ratio of extra drainage area to upstream area.

1. Aligned uses R plus the median of H for robustness against brief disturbances.
2. Balance uses R plus the mean of H, preserving the measured pre-event volume.
3. Ratio multiplies R by the ratio of total D to total R over those hours, bounded from zero to 1+a. If R has zero total hold the aligned rule.
4. Local adds a times R, then matches mean water volume over the previous 24 hours by applying a fixed residual. This assumes the extra area has the same runoff per area and same travel as the main inflow.
5. Distributed instead uses the trapezoidal mean of U and R as the proxy contributing to local runoff. This represents shorter travel along some tributaries. Match prior volume as above.

Apply the estimated net source only at the outlet. Use downstream data strictly before the trigger. At nonnegative bounds show the additional clipping volume. Require the full water account through the outlet to close within 0.00001 m³. Publish the net contribution separately from storage and from numerical errors. Keep every event including coverage losses. Inspect the January 2017 water imbalance and 3 January 2026 missed threshold separately, with no event-specific adjustments.

## Decision and limits

Apply the original four clocks and discharge, volume and event-count gates against the fixed lag and the two-store comparator independently. The median aligned rule is the primary test. Other treatments are exploratory. State leave-one-out stability. Require the number of missed half-height events not to increase before treating any timing gain as useful. These diagnostics use observed upstream data throughout and cannot establish forecast skill. Additional independent periods are required before considering any implementation.
