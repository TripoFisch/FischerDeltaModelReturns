# How much do section errors matter for Fischer mixing and residence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-transport-20261229.html) · Field hydraulics · 2026-12-29 · completed

Modest section errors can greatly change Fischer dispersion at the same flow.

## Question

An apparently small geometric miss can affect residence time and dispersion more heavily than velocity alone. How much of this leverage appears in measured sections?

## Method

Using only measured positive area, width and discharge, compute bulk travel seconds per kilometre and the geometric factors of Fischer longitudinal dispersion and Elder lateral spreading. Hold the same hypothetical positive slope in both estimates. Compare production, the fixed development winner, the robust and constrained alternatives. Report multiplicative errors and extremes. These are geometric sensitivities only. No tracer or salt measurements are used and the reference is not independently measured dispersion.

## Measured

A reduction in physical-shape error is insufficient if residence or dispersion sensitivity worsens on common sites. Retain numerical checks against the installed Sturgeon native formulas. No predictive skill claim for unobserved transport.

## Results

The native-function ratio checks confirmed that longitudinal dispersion varies with the width-to-area ratio raised to 3.5 at fixed slope and discharge. The control's 90th percentile multiplicative discrepancies were 4.85 and 6.23 in the two years.

One-year weighting gave factors of 5.68 and 5.85. The method-aware estimate gave 4.88 and 5.34. The 2023 transport penalty accompanied a larger geometric travel-time error.

## Physics

The factor follows from the same width, area and shear geometry. It is a model sensitivity, not a measurement of tracer spreading.

## Prediction

No direct observed dispersion or salt score is available here. The selected changes worsened at least one 2023 transport proxy.

## Decision

Require separate time-of-travel or tracer measurements before treating a section change as a salt-transport improvement.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-transport-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-transport-20261229.json)
