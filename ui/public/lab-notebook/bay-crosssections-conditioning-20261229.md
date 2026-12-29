# How sensitive is the geometry to discharge error at a bench edge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-conditioning-20261229.html) · Field hydraulics · 2026-12-29 · completed

The apparent absence of large width jumps was a consequence of never activating a shelf.

## Question

A discontinuous width change can magnify a small flow error even when modelled discharge and stored area are continuous.

## Method

Compare predicted width, area and mean depth at flows 5% below and above observed flow. Count fitted bench crossings and events where width changes by more than 50%. Retain signed slope diagnostics for the production and alternate methods. Test the transport and median magnitude of the resulting changes without using later geometry as a predictor. Compare the fitted transition against earlier survey locations only as a diagnostic.

## Measured

A discontinuous model cannot be recommended for routing if a small flow change repeatedly creates large unexplained width jumps. Keep rating continuity and measured support separate. Show failures explicitly.

## Results

Perturbing measured flow by 5 percent each way produced no bench crossings and no width jumps by a factor over 1.5 in the 227 and 287 held rows. The production maximum absolute log-width change was approximately 0.052 in each year.

The trapezoid variants had a maximum log-width change near 0.038 in both years. Every bench had reverted to the smooth strip model before this test. Synthetic sections separately verified that a real threshold can produce a jump.

## Physics

Smooth behavior without a fitted bench cannot test the sensitivity of an actual inundating floodplain.

## Prediction

There is no active real-world shelf case here to validate its transition behavior.

## Decision

Keep the discontinuity audit for a measured-profile study. Do not promote from a test with zero threshold crossings.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-conditioning-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-conditioning-20261229.json)
