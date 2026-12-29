# Does a more flexible physical model win outside its development visits?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-moonshot-20261229.html) · Field hydraulics · 2026-12-29 · completed

The independent challenger won development by less than two thousandths in log-error units and failed to transfer consistently.

## Question

The original 22 candidates have their own fixed selector. Can a separate, higher-risk physical or survey-aware challenger transfer better?

## Method

Keep the first selector unchanged. Evaluate the explicit geometry and method alternatives as a separate challenge with the same training, score and cutoff rules. Rank one challenger by the same 2021–22 area, width and depth objective before the held 2023 and 2024 exposures. Keep the selected method fixed across sites, compare against production and the original challenger, and repeat the same station resampling and geometry-derived transport diagnostics. No unreachable method or known-location oracle can compete. Preserve original losers.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

Of 13 alternatives, the method mixture using earlier flows ranked first at 0.3405 against production at 0.3420. It made 10 of 26 site area errors more than 5 percent worse in 2023 and 13 of 30 worse in 2024.

The area reductions had 95 percent paired intervals from −0.051 to 0.019 and −0.026 to 0.074. Neither excludes zero. The 2023 depth result was also adverse.

## Physics

Estimating the likely survey configuration from flow did not capture enough of the hydraulic variation, and none of the extra benches qualified.

## Prediction

The aggregate 2024 area improvement came with multiple large site regressions. The independent alternative missed the predeclared gate.

## Decision

Retain the original model. A separately measured profile offers a more defensible next test than another unconstrained inverse fit.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-moonshot-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-moonshot-20261229.json)
