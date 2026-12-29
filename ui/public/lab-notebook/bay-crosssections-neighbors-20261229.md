# What error might nearest-station borrowing create?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-neighbors-20261229.html) · Field hydraulics · 2026-12-29 · completed

Removing the local gauge and borrowing a nearby section raised area errors substantially.

## Question

When a registered gauge has no direct survey, a geometry borrowed several kilometres away can distort width, speed and storage. How large could this be where both stations have known sections?

## Method

At each eligible release or main site on a multi-station reach, remove its own training surveys and those of any matching shape site. Keep only earlier training rows. Exercise the registered nearest-shape fallback and identify its donor. As alternatives use a log interpolation of upstream and downstream section predictions where two donors bracket the omitted station and an inverse-distance average of all other direct stations on that reach. Do not let an unavailable bracketing comparison displace a nearer control. Compare measured section predictions at the held station's own observed flows, stratified by extrapolation of donor range. Keep actual unsupported reaches explicit. Test 2023 and 2024 independently.

## Measured

This is a counterfactual loss-of-information experiment. Require improvement over the matched nearest donor in both years with no station over 5% worse and physically valid predictions. Do not change active source identities.

## Results

The 2023 experiment covered 141 sections at 16 sites. Area log error increased from 0.273 to 0.543 for nearest substitution. In 2024, 188 sections at 19 sites increased from 0.324 to 0.496. Inverse distance reduced the borrowed errors to 0.517 and 0.494.

Bracketing improved area error from 0.463 to 0.388 on six matched 2023 sites but changed 0.480 to 0.489 on seven 2024 sites. Inverse distance made five and four site area errors over 5 percent worse than nearest.

## Physics

Knowing distance along a river does not specify its width, depth, hydraulic control or floodplain connectivity.

## Prediction

The alternative donor rules did not clear the no-regression requirement. The experiment deliberately removed otherwise available observations.

## Decision

Keep local measurements where available. Investigate measured analog profiles for missing sections before changing how they borrow.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-neighbors-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-neighbors-20261229.json)
