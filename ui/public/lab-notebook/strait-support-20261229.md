# Can the coast, Bay and Carquinez be tested on the same clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-support-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Seven level gauges and four working current stations can be compared, with important gaps.

## Question

Which water-level and current stations can support a fair forecast comparison from the exposed coast to the head of the Bay?

## Method

Inspect CO-OPS water levels, predicted tides, hourly current vectors, current predictions and station metadata. Cover Point Reyes, San Francisco, Alameda, Richmond, Redwood City, Martinez and Port Chicago, plus every live San Francisco Bay PORTS current meter listed by NOAA. Try both the station catalog and individual metadata. Preserve geographic coordinates, active depth and exact reporting clocks. Do not convert a range bin to a fixed depth without a deployment specification.

Check one published SFBOFS station forecast file for the 09 UTC cycle on October 1, 2024 for schema, units and station identity only. Allow another October 2024 day in ascending order if absent. Inspect coordinates and times but no target readings, residuals or accuracy in 2024. Check the mapped coastline and intersections against the region files. Record source hashes.

## Measured

Count frequency, finite readings, quality flags, overlaps and missing support. Require an identified station and measurement definition. Treat separate stations on a common pier as different instruments until verified. Keep point and profile, major-axis and vector, level anomaly and absolute stage distinct. A station that fails exact identity may be useful for internal validation but is ineligible for an external win. Report all unavailable gauges and stop at inventory without a skill claim.

## Results

In 2024 the hourly tide record offered 8,784 paired hours at Point Reyes and 8,494 at Port Chicago. At San Francisco only 3,840 hours survived the missing-data and quality checks.

Four PORTS stations supplied some velocity data. The Golden Gate catalog entry is a prediction point with no current record for scoring.

## Physics

A point velocity, a side-looking beam and an integrated discharge observe different things. The meter’s clock and measured depth both matter.

## Prediction

This is an inventory. No error could be assigned to an absent measurement.

## Decision

Keep the explicit station and timing masks for all comparisons.

## Limitations

Missing values and agency revisions limit historical support. Continuous monitoring in the catalog does not guarantee a usable history.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the explicit station and timing masks for all comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-support-20261229.json)
