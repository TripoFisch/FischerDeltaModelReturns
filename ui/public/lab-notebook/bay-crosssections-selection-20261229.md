# Can a model chosen without looking at later years clear both field tests?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-selection-20261229.html) · Field hydraulics · 2026-12-29 · completed

Neither the selected field fit nor the independent higher-risk selection qualified.

## Question

Many exploratory closures are possible. Can we select one before inspecting held years and distinguish an aggregate gain from repeated site losses?

## Method

Freeze all candidates, thresholds and scripts before new acquisition. Fit 2017–20 on 2021–22 development only. Rank eligible methods on the arithmetic mean of site-balanced root mean square log errors of area, width and depth. Exclude methods using target width or any other held information. Preserve a global ranking even if no candidate improves development. Keep the selected method fixed for the 2017–22 refit and separate 2023 and 2024 evaluation. No change to comparison dates, input requirements or promotion rule after opening the final panels.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

All 22 primary estimators, including production, were fixed before retrieval. The 2021–22 selection chose one-year weighting. File hashes and the independent challenger were recorded before scoring the 2023 and 2024 panels.

The first finalist lost 2023 area and depth. It improved 2024 area while worsening median depth. The second also lost area in 2023 and improved it in 2024. No retrospective swaps were made.

## Physics

A change in which flows get measured between years can reverse the ranking of stationary section laws.

## Prediction

Selections were frozen at 06:17:39 UTC. The held comparisons were hashed at 06:18:28 UTC. Changing the winning candidate now would consume those years as development evidence.

## Decision

Keep the current estimator. Use all four years as development only for follow-ups based on these outcomes.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-selection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-selection-20261229.json)
