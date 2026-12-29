# Does the synthetic compound section conserve water and yield a unique flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-quadrature-20261229.html) · Field hydraulics · 2026-12-29 · completed

The explicit cross sections passed the synthetic volume and inverse-flow checks.

## Question

A geometry that fits observations but lacks an invertible rating or a consistent storage curve cannot drive transport.

## Method

Sweep a seeded grid of cross sections. Compare integrated width against exact area below and above the shelf excluding the nondifferentiable crest. Check positive capacity increments and mass-preserving inferences across ordinary Manning, hydraulic-radius, rough shallow strips, inactive benches and uniform floodplain conveyance. Perturb threshold and bracket assumptions and independently check analytic section volume and inverse discharge.

## Measured

Require normalized area and inverse flow errors below one in a million, no negative contribution, no missing shelf transitions, no use of surveyed field records and full disclosure of any failed invariants.

## Results

Across 12 designs per law and eight laws, the largest normalized numerical error among storage, inversion, derivative and continuity checks was 4.85 times 10 to the minus 8. The registered ceiling was one part in a million.

The test verified the rising discharge relation, positive dimensions, surveyed area recovered by independent quadrature and the expected change in top width at a shelf. No field survey was required.

## Physics

Continuity of stored area and conveyance at first flooding can coexist with a jump in width.

## Prediction

Synthetic correctness does not establish predictive skill or whether any real shelf is present.

## Decision

Retain the independent checks for later research into measured channel sections.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-quadrature-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-quadrature-20261229.json)
