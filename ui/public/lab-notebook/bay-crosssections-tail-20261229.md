# Does a fitted high-flow branch become implausible beyond the measured range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-tail-20261229.html) · Field hydraulics · 2026-12-29 · completed

The alternatives for flows beyond the measured range traded one error for another.

## Question

A log hinge can imply velocities that slow extremely at high flow, or shrink a river abruptly beyond the last calibration survey. Can a physical continuation help?

## Method

Keep each original fit unchanged inside its training discharge range. At either endpoint continue with a continuous envelope. Compare a bound on outside area and width slopes, a fixed-width Manning extension, a shallow-flow extension and a region-independent single-power continuation bounded to nonnegative velocity and depth exponents. Use an observed-width spread sensitivity only at prior surveys. Score all outside-range observations and report in-range equality.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

Only 15 held sections in 2023 and five in 2024 fell outside each site's calibration span. Continuing with fixed width and Manning scaling changed area log error from 0.244 to 0.204 in 2023 but from 0.247 to 0.271 in 2024.

In 2023 that alternative increased mean-depth log error from 0.509 to 0.767. A shallow-law extension gave 0.515. A bounded continuation left the result effectively unchanged. Synthetic checks preserved exact in-range predictions.

## Physics

Poor width extrapolation can hide a depth error even when area looks better.

## Prediction

The small outside sample and opposing results do not support a global tail change.

## Decision

Reject the fixed extension. Retain the in-range invariance test for any future measured-profile closure.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-tail-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-tail-20261229.json)
