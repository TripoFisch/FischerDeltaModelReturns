# Would more recent surveys represent migrated banks better than a long-term fit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-movement-20261229.html) · Field hydraulics · 2026-12-29 · completed

One-year age weighting won development but failed on the 2023 sections.

## Question

Sediment, relocation or vegetation can change geometry over years. Does modest age weighting or season conditioning improve the estimate when measurements are scarce?

## Method

Compare the single-power model to age-weighted estimates at the fixed training cutoff with half lives 365 and 730 days, using every training measurement. Separately add a smooth sine and cosine seasonal residual to area and width with ridge penalty 10, applying only the known target date. Report effective training size, raw and year-specific losses. No use of the subsequent observation date to update through an unverified survey.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The development objective was 0.310 for 365-day weighting, 0.321 for 730 days and 0.342 for production. Once refitted through 2022, the one-year version raised 2023 area log error to 0.347 from 0.300.

The same model improved 2024 to 0.349 from 0.362. Two-year weighting gave 0.312 and 0.338. A seasonal adjustment gave 0.304 and 0.353. The fitted date response cannot establish bank movement.

## Physics

Recent observations could capture a moved channel. They can also overweight a period with unusual flow or one survey method.

## Prediction

None passed both years. The 2023 losses remained after restricting the sample to unique visits.

## Decision

Reject the common age or seasonal correction. Test physical change and sampling separately.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-movement-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-movement-20261229.json)
