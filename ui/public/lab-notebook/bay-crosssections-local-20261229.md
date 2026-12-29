# Can a field-estimated depth exponent be stabilized?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-local-20261229.html) · Field hydraulics · 2026-12-29 · completed

Local depth exponents did better than fixed powers but did not beat the current law consistently.

## Question

Two reference readings sometimes failed because an uncertain depth slope was overinterpreted. Does an uncertainty-weighted exponent on the available surveys improve transfer?

## Method

At each training station compare log depth response to log unit discharge, bounding local slope between 0.2 and 0.8, and shrink a second version toward 0.5 using the preceding laboratory prior spread of 0.15 and the local regression variance with a 5% log-depth noise floor. Contrast the two anchors nearest the lower and upper quartiles in unit discharge, with the same prior. Fit width on earlier measurements only and keep application target width unavailable. Report degraded sites and domains as well as aggregate error.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

The bounded and uncertainty-shrunk regressions both gave area log errors of about 0.305 in 2023 and 0.345 in 2024. Production had 0.300 and 0.362. The two-anchor estimate lost in both years at 0.387 and 0.403.

Using later measured width improved the shrunk estimate to 0.282 and 0.289. That input is unavailable for real prediction. Its median depth errors with estimated widths were 12.07 and 15.91 percent.

## Physics

Local width uncertainty propagates into unit discharge and the fitted depth law. Two anchors can miss a change in inundated cross section.

## Prediction

The improvement in 2024 did not repeat in 2023, and the apparent known-width gain cannot qualify.

## Decision

Keep a local physical exponent as a research diagnostic. Reject two-anchor replacement.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-local-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-local-20261229.json)
