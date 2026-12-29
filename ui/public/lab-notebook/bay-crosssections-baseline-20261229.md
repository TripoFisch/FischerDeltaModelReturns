# How accurate is the original hydraulic geometry at later measured flows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-baseline-20261229.html) · Field hydraulics · 2026-12-29 · completed

Sturgeon's current area law typically missed the surveyed area by about 12 to 13 percent across sites.

## Question

Can Sturgeon's existing fitted geometry reconstruct the areas, widths and depths encountered at later field visits?

## Method

Apply the actual channel.fit method to every direct station with an eligible training fit. Use the in-memory agency-store result over the bounded training years. Score area, width, mean depth, bulk speed and separately recorded velocity at each later positive observed discharge. Report held stations and rows with insufficient support. Use equal station weight and also a pooled-visit result. Do not label this exercise independent velocity or stage forecasting.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The known-flow comparison covered 227 sections at 26 stations in 2023 and 287 sections at 30 stations in 2024. Median site errors for area were 12.90 and 12.33 percent. Width errors were 9.16 and 10.51 percent.

Mean depth errors were 8.47 and 12.95 percent. Bulk speed missed by 11.72 and 12.12 percent, while separately reported speed missed by 11.79 and 12.05 percent. The Bear River near Wheatland had the highest area log error in both years.

## Physics

Because observed discharge is supplied, an area error determines the relative bulk velocity error. These results do not establish flow forecast accuracy.

## Prediction

Site-balanced area log errors of 0.300 and 0.362 expose larger tails than the median errors alone suggest.

## Decision

Keep this control. Trace the mismatches at Wheatland and distinguish channel shape from survey location before further fitting.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-baseline-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-baseline-20261229.json)
