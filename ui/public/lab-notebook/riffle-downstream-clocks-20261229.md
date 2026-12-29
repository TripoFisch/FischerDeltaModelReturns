# Do changing branch or clock assumptions reverse the conclusion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-clocks-20261229.html) · Bringing a documented inlet change down the Feather · 2026-12-29 · completed

Temperature improvements persisted on cleaner observations and after delaying incoming observations.

## Question

How sensitive are gains to timestamp basis and known incomplete periods?

## Method

Repeat hourly assembly with the final hour withheld, the alternative civil clock, and under complete unflagged target restrictions. Confirm forecast support and exact agreement of earlier launch temperatures. Record annual totals, closure and nominal versus strict coverage, and distinguish an unsupported route from observed temperature error.

## Measured

Require lower FTA and equal-station Feather daily and day-14 root mean square errors versus the earlier pulse forecast in both 2024 and 2026. Eight-site pooled error cannot rise, no site may worsen over 0.05°C. No additional missed or false daily departures from the existing two temperature windows under nominal and ±0.3°C target shifts. Preserve unfavorable episodes. Passing supports another research transfer only.

## Results

Of 96 launches per summer, 95 and 96 met the nominal branch check and 95 and 86 met the stricter check. On complete unflagged targets the selected daily error improved from 0.838 to 0.746°C and 1.017 to 0.922°C.

Withholding the last hour gave daily error of 0.739°C and 0.906°C. Using the civil alternative yielded 0.737°C and 0.907°C. Both versions beat the matched earlier forecast.

## Physics

Neither clock sensitivity fully accounts for the downstream response.

## Prediction

No alternate timestamp interpretation or meter correction is indicated by these gains.

## Decision

Preserve all timing checks and retain the original timestamps.

## Limitations

Transfer the public DWR operating scenario through observed flow fractions to three lower Feather stations. Weather forecast and 96 overlapping launches per summer as previously archived. The upstream and lower data have been examined. Actual withdrawal temperature, pumping and route-specific travel times are unknown. No new measured outcome, 2025, operational update or access to later water as an input.

Later summers have been studied previously. Temperature in the reservoir supply, mixing along the two paths and actual operating instructions are not observed here. Historical gains do not establish forecast skill on unseen years.

## Reproduction

Run python -B verify_final.py public, then the numerical checks in reproduce.md using the original public archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-clocks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-downstream-clocks-20261229.json)
