# Are apparent gains larger than site and instrument uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-coverage-20261229.html) · Field hydraulics · 2026-12-29 · completed

The one-year weighting made 2023 area accuracy worse even after resampling stations.

## Question

Do a few unusual river visits determine the ranking, especially at drought or flood flows?

## Method

Keep the full primary result. Compare equal station weights and pooled visits, separate observations above and below the training span, high and low flow quartiles based on training thresholds, and winter and summer months. Use 4,000 paired resamples by station with seed 292026 for the frozen challenger versus production. Perturb discharge inputs and observed target area and width by 5% separately as sensitivity cases. Keep early and late years distinct. No uncertainty parameter is a claim about sensor specifications.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The 2023 change in area log error favored production by 0.047. The paired 95 percent resampling interval for reduction was −0.088 to −0.010. Eleven of 26 stations became over 5 percent worse. The 2024 reduction was 0.014 with interval −0.029 to 0.068 and eight large regressions.

With unique visits only, the 2023 control and weighted errors were 0.302 and 0.352. The corresponding 2024 errors were 0.415 and 0.419. Perturbing 2023 input flow by 5 percent each way placed the weighted error between 0.339 and 0.357.

## Physics

The controls account for station balance and plausible measurement perturbations. Neither is a manufacturer accuracy claim.

## Prediction

Uncertainty does not rescue the aggregate 2023 loss. The apparent 2024 gain is sensitive to the sample.

## Decision

Reject promotion. Retain the paired station, rare-flow and visit-identity checks.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-coverage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-coverage-20261229.json)
