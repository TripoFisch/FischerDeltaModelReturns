# Can a historical publication use the correct survey clock without changing live behavior?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-censor-20261229.html) · Field hydraulics · 2026-12-29 · completed

Two isolated changes kept historical geometry independent of later visits without changing the default synthetic live behavior.

## Question

A synthetic late visit changed the production fit after the requested historical cutoff. Which callers already protect against that exposure?

## Method

Read the existing publisher, calibration and three validation callers. Keep them unmodified. Prepare a small optional research diff in the evidence folder that passes the historical cycle time to the publication shape wrapper only in hindcast mode and includes surveys through that time. Test equivalent filtered calls at the lower ten-year boundary, immediately before, at and after the cycle. Include non-USGS same-place older fallback, neighbor borrowing and a uniform reach. Compare alternative upstream filtering with a second approach in the shared fit and with unmodified calls. Include current-calibration limitations and field revision clocks.

## Measured

Require no response to later measurements, exact inclusion at the observed cutoff, stable results under different wall clocks, preservation of all already cropped shapes and unchanged live calls. Keep the patch research-only. Do not infer that older scored forecasts were affected without a specific archive.

## Results

The original and both candidate copies of 2.1.3 passed 13 existing regressions each. Each candidate passed ten additional clock and fallback checks. The first attempt with stale 1.2.0 package metadata failed a release assertion. Rebuilding from the actual 2.1.3 package in temporary directories resolved it without weakening the assertion.

With the cutoff active the area stayed at 7.096 square metres. A visit at the exact upper limit changed it to 7.542, while a visit one second later had no effect. The unclocked path retained 10.036.

## Physics

Filtering at the publication boundary addresses the demonstrated exposure more narrowly than changing every clocked shared fit. Later source revisions remain a separate issue.

## Prediction

The checks establish time isolation in the tested paths. They provide no gain estimate for issued forecasts.

## Decision

Retain the narrower wrapper patch for review alongside the alternative shared filter and regression harness. Neither was applied to production.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-censor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-censor-20261229.json)
