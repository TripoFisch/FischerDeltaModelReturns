# Is expected fall cooling already in the model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-overlap-20261229.html) · Bringing a documented inlet change down the Feather · 2026-12-29 · completed

Removing previously anticipated seasonal cooling helped one summer and hurt the other.

## Question

Would adding a new drop count part of an anticipated change twice?

## Method

Limit the new cooling to the amount not already forecast at FTA from issue to each lead. Compare the residual after subtracting the earlier smooth seasonal change over the same dates. Include an unadjusted case and a version limiting warming and cooling separately, with no later observations.

## Measured

Require lower FTA and equal-station Feather daily and day-14 root mean square errors versus the earlier pulse forecast in both 2024 and 2026. Eight-site pooled error cannot rise, no site may worsen over 0.05°C. No additional missed or false daily departures from the existing two temperature windows under nominal and ±0.3°C target shifts. Preserve unfavorable episodes. Passing supports another research transfer only.

## Results

For the bounded direct path with two mixed volumes, accounting for the previous annual signal changed daily error from 0.781 to 0.771°C in 2024 and from 0.911 to 0.920°C in 2026.

Allowing instead for the entire previous FTA change gave 0.789 and 0.942°C. None of these alternatives identifies how much of the prior forecast came from the inlet.

## Physics

An existing change in temperature may include atmosphere and mixing as well as the inlet.

## Prediction

The attempted separation did not improve both years.

## Decision

Retain the unadjusted calculation as the main comparison.

## Limitations

Transfer the public DWR operating scenario through observed flow fractions to three lower Feather stations. Weather forecast and 96 overlapping launches per summer as previously archived. The upstream and lower data have been examined. Actual withdrawal temperature, pumping and route-specific travel times are unknown. No new measured outcome, 2025, operational update or access to later water as an input.

Later summers have been studied previously. Temperature in the reservoir supply, mixing along the two paths and actual operating instructions are not observed here. Historical gains do not establish forecast skill on unseen years.

## Reproduction

Run python -B verify_final.py public, then the numerical checks in reproduce.md using the original public archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-overlap-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-downstream-overlap-20261229.json)
