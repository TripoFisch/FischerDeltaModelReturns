# Does a fitted break represent a real flow transition or a fragile sampling effect?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-one-vs-two-20261229.html) · Field hydraulics · 2026-12-29 · completed

Adding a fitted break helped in one field year and hurt in the next.

## Question

The current criterion can choose one power law or two. Is the extra branch useful beyond the calibration flows?

## Method

Compare the production branch choice with forcing the same native single-power area and width fits. Report training breakpoints and counts, slopes on each side, area and width monotonicity, observed range and extrapolation. Include a continuous shoulder around the chosen break using a differentiable soft positive-part in log flow at width 0.15. Preserve asymptotic slopes. Test width and depth losses independently.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The current algorithm chose eight hinges in the 30 supported through-2022 fits. A mandatory single law had area log errors of 0.304 and 0.344, compared with 0.300 and 0.362 for the production control.

Smoothing the transition gave area errors of 0.298 and 0.359. Its median area errors matched the original 12.90 and 12.33 percent. The constrained response audit still matters for the underlying slopes.

## Physics

A continuously turning slope can remove an abrupt derivative without recovering a missing branch or bank.

## Prediction

The smoothed alternative shows small descriptive gains but was not the selected challenger. It did not reduce both required median errors.

## Decision

Keep the existing hinge and preserve the smooth shoulder as a possible later test on independent data.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-one-vs-two-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-one-vs-two-20261229.json)
