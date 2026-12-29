# Can a stronger inlet calendar improve the wider watershed calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-transfer-20261229.html) · Bringing a documented inlet change down the Feather · 2026-12-29 · completed

The locked 2023 choice reduced lower Feather temperature error and passed the registered checks in both later summers.

## Question

How does the best 2023 temperature candidate compare outside its training period?

## Method

Lock by the lowest average daily and final-day error ratios to the earlier approach at FTA and for the lower Feather, including the original estimate. Keep the best changed calculation separately. Compare with the latest hourly and daily observations, earlier pulse model and equal-date errors, the seven disjoint fortnights and 14-start omissions. Report the effect at every station.

## Measured

Require lower FTA and equal-station Feather daily and day-14 root mean square errors versus the earlier pulse forecast in both 2024 and 2026. Eight-site pooled error cannot rise, no site may worsen over 0.05°C. No additional missed or false daily departures from the existing two temperature windows under nominal and ±0.3°C target shifts. Preserve unfavorable episodes. Passing supports another research transfer only.

## Results

The scheduled step sent through one mixed basin and the direct branch reduced day-14 error from 0.903 to 0.780°C in 2024 and 1.085 to 1.006°C in 2026. Across eight stations the errors fell from 0.669 to 0.608°C and 0.795 to 0.755°C.

Daily gains held over seven disjoint windows and with equal weight per observed date. Omitting August 17–30 starts produced a 0.051°C daily loss in 2026. Much of the improvement depends on one seasonal transition.

## Physics

The delayed response is consistent with a managed change. This comparison cannot isolate actual reservoir heat flux.

## Prediction

The wider gain justifies another season and earlier years. These dates alone do not warrant deployment.

## Decision

Use this fixed choice as the primary independent challenger.

## Limitations

Transfer the public DWR operating scenario through observed flow fractions to three lower Feather stations. Weather forecast and 96 overlapping launches per summer as previously archived. The upstream and lower data have been examined. Actual withdrawal temperature, pumping and route-specific travel times are unknown. No new measured outcome, 2025, operational update or access to later water as an input.

Later summers have been studied previously. Temperature in the reservoir supply, mixing along the two paths and actual operating instructions are not observed here. Historical gains do not establish forecast skill on unseen years.

## Reproduction

Run python -B verify_final.py public, then the numerical checks in reproduce.md using the original public archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-downstream-transfer-20261229.json)
