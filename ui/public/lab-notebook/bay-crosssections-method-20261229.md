# Is a supposed hydraulic transition really a change in how crews measure the river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-method-20261229.html) · Field hydraulics · 2026-12-29 · completed

Knowing how a later section was surveyed did not consistently recover a better estimate.

## Question

Wading, bridge and boat visits may sample different locations. Does that explain errors attributed to bends or channel shape?

## Method

Build station training residuals around the same single-power relation. Estimate conditional median residuals for method and horizontal location classes only when represented in earlier surveys. Shrink toward zero with four prior visits. Compare a soft prediction based on earlier neighboring discharge in log flow, a fixed training median and a class prediction using the nearest calendar season as well. As an unattainable upper bound apply actual later measurement type or distance after producing the legal forecasts. Do not call that oracle a deployable adjustment. Keep chronological and unique-visit checks.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The lawful method mixture used earlier sections at similar discharges. Width log error improved in 2023 from 0.244 to 0.230 but changed from 0.253 to 0.257 in 2024. Area rose to 0.313 in 2023 and fell to 0.352 in 2024.

Giving the model the actual later method after prediction increased 2023 area error from the 0.304 single-power reference to 0.326. In 2024 both were about 0.344. The unique-visit alternative retained the 2023 loss against production.

## Physics

Different survey techniques and locations can sample different water. A broad method class is a poor proxy for the actual cross section.

## Prediction

The final width and area results changed sign by year. Later measurement metadata cannot make a usable operational feature.

## Decision

Reject a general method correction. Investigate individual visits and section identity without assigning blame to the instrument.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-method-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-method-20261229.json)
