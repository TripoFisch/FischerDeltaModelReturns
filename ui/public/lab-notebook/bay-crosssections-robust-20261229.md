# Does a field outlier dominate the hydraulic fit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-robust-20261229.html) · Field hydraulics · 2026-12-29 · completed

Reducing the influence of unusual past surveys improved width, with mixed results for area.

## Question

Can a robust joint residual reduce the influence of a distant or unusually shaped visit without deleting observations?

## Method

Fit a shared log-flow design for width and area with an iteratively reweighted Huber norm using center and median absolute deviation from training only. Keep a minimum residual scale of 0.05 logarithmic unit, cutoff 1.5 and at most 20 iterations. Contrast one power law and the original production break if identified. Include a separate robust depth response to unit discharge on the stable width fit. Keep a raw complete-case control and never winsorize later measured values.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

Robust single-law width log errors were 0.223 and 0.241, against 0.244 and 0.253. Area errors changed to 0.316 and 0.343, losing in 2023 and improving in 2024.

Fitting robust slopes around the original break reached 0.310 and 0.361 in area. Robust unit discharge reached 0.318 and 0.341. None beat production in 2023 on this metric.

## Physics

An unusual section may be real. Training weights do not establish a defective gauge.

## Prediction

All held observations remained in the primary comparison. Better widths did not establish a reliable gain in stored volume.

## Decision

Do not replace the shared production fit with a robust estimator on these results.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-robust-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-robust-20261229.json)
