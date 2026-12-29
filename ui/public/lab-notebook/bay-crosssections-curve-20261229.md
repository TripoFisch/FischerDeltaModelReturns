# Can a continuously changing section adapt where one fitted hinge cannot?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-curve-20261229.html) · Field hydraulics · 2026-12-29 · completed

Smooth monotone sections improved depth, but their area performance depended on the test year.

## Question

Does a smooth nonnegative set of unit-flow, depth and width exponents represent irregular benches and partially flooded sections?

## Method

Fit a convex least-squares log-section model with nonnegative piecewise slopes over three fixed earlier flow bands, knots at measured training terciles. Constrain area exponent to the sum of width and depth slopes and add a velocity slope so all three sum to one. Compare L2 curvature penalties of 1 and 10 and a fixed single-segment constrained variant. Keep slope bounds and conservation explicit. Report if the positivity gate fails for real overbank depth decreases.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The three-band curve reduced depth log error from 0.290 to 0.262 in 2023 and 0.289 to 0.266 in 2024. The stronger smoothing penalty gave 0.274 and 0.266.

For area, the less smoothed curve gave 0.325 and 0.354. The smoother curve gave 0.306 and 0.343. Both lost against the 0.300 control in 2023. All constrained fits passed the monotonicity grid audit.

## Physics

The slope simplex keeps width, depth and speed responses nonnegative. A real inundated shelf can still reduce average depth as water rises.

## Prediction

A depth gain alone cannot support adoption when area and median errors regress elsewhere.

## Decision

Retain monotone responses as a comparison for simple sections. Require separate physical evidence before applying the restriction to floodplains.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-curve-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-curve-20261229.json)
