# Can a heat pulse pass through a reservoir without creating extra energy?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-continuity-20261229.html) · Bringing a documented inlet change down the Feather · 2026-12-29 · completed

The atmospheric and inlet responses closed the heat balance for the two candidate storage geometries.

## Question

Does the age distribution transfer an inlet change and atmospheric heating with the same heat budget?

## Method

Construct inlet kernels for one mixed pool and two unequal volumes using the density of departure age discounted for atmospheric exchange. Integrate the daily-average overlap weights. Check zero and constant changes, nonnegativity, the sum of stationary air and inlet gains, repeated release support, and agreement with increasingly fine earlier finite-balance steps.

## Measured

For positive replacement rates require nonnegative causal weights, total unit gain within 10⁻¹⁰ and convergence to the earlier independent balance as the step decreases. Unsupported launches must retain the existing forecast.

## Results

Across seven rates the combined steady gains differed from one by less than 1.6 × 10⁻¹⁵. All inlet weights were nonnegative and the pulse began only after the imposed change.

The maximum two-volume discrepancy against the previous time steps fell from 0.0756 to 0.00505°C as steps per day rose from eight to 128. The unsupported-flow test left the previous forecast intact.

## Physics

For fixed release and the specified geometries, the inlet transfer complements the earlier atmospheric response.

## Prediction

A correct numerical balance cannot identify the real withdrawal path.

## Decision

Retain the inlet calculation as a physical reference.

## Limitations

Transfer the public DWR operating scenario through observed flow fractions to three lower Feather stations. Weather forecast and 96 overlapping launches per summer as previously archived. The upstream and lower data have been examined. Actual withdrawal temperature, pumping and route-specific travel times are unknown. No new measured outcome, 2025, operational update or access to later water as an input.

Later summers have been studied previously. Temperature in the reservoir supply, mixing along the two paths and actual operating instructions are not observed here. Historical gains do not establish forecast skill on unseen years.

## Reproduction

Run python -B verify_final.py public, then the numerical checks in reproduce.md using the original public archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-continuity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-downstream-continuity-20261229.json)
