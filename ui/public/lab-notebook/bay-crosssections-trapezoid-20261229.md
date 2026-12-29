# Can an integrated channel shape transfer better than independent area and width curves?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-trapezoid-20261229.html) · Field hydraulics · 2026-12-29 · completed

A fitted physical trapezoid did not recover the later surveyed area as well as the current power laws.

## Question

A fitted width and a fitted area do not necessarily integrate to the same stage geometry. Can enforcing an explicit cross section help on later observations?

## Method

Fit a bottom width B, total side expansion rate Z and unit conveyance using training section geometry only. Width at level h is B plus Z h and area is B h plus half Z h squared. Fit a divided-strip Manning closure, then a wetted-perimeter closure. Require positive dimensions, a strictly increasing discharge and inversion using only measured target flow. Fit log width and log area jointly with equal weight and include a rectangular control. Use training median-flow width and area only to normalize the unknowns. Do not use held depth or a future bankfull level in inference.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

Against control area log errors of 0.300 and 0.362, the integrated strip model gave 0.377 and 0.400. The wetted-perimeter alternative gave 0.386 and 0.406. The rectangle gave 0.392 and 0.401.

The strip model improved 2023 width log error from 0.244 to 0.235 but raised depth error from 0.290 to 0.403. The radius model produced a similar tradeoff.

## Physics

Integrating width over depth gives a self-consistent section. The available visits do not identify a single trapezoid and uniform roughness that explain all conditions.

## Prediction

No explicit section variant improved area in either year.

## Decision

Reject universal inferred trapezoids. Separate reconstruction with independently measured profiles from an inverse fit to sparse rating visits.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-trapezoid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-trapezoid-20261229.json)
