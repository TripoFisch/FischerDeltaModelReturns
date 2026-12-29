# Can the two ends of the tidal salt swing move separately?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-ends-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Treating high and low salt separately gave a small average regional gain and a large new loss on October 18. The simpler midpoint was competitive.

## Question

Can a moving freshwater edge or retreating salt supply be detected before launch from the high-salt and low-salt parts of earlier tides?

## Method

Test a two-endmember interpretation at every supported gauge. Compare the last 25 hours of upper and lower observed salt with the first 25 simulated hours using 10th and 90th percentiles and at least 75 earlier finite readings. Interpolate the end corrections according to each simulated position in that first-cycle range, bounded to the end values. Require the initial range to exceed tolerances. Retain the tidal adjustment as a separate control and test dropping it to avoid double counting. Use the same five-day and graph-only clocks, one-cycle and simple uniform end corrections.

An alternative uses the previous 25-hour change at the fresh and salty ends to damp a stale offset. At either end shrink only changes opposed by the closing trend, capped at zero without reversing sign. Include an alternative sensitive only to a disagreement in direction between the two levels and a wrong-direction check. A separate history-only approach uses the two observed prior endpoints to move a purely astronomical prediction by a bounded single extra cycle, with no later hydraulic state.

Compare against earlier estimates at the whole network, matched gauges and Port Chicago. Include meter-only support, first five days, week two and final day. Stress cutoff delay and ±3% training scale. Preserve gains and losses. No validation-based retuning.

## Measured

Require gains across dates, locations, controls and delays. Diagnose whether high or low salt has more persistent error. Separate conditional replay from station-only estimates.

Reject a clock overlap or unknown digest. Preserve adverse and missing results. No promotion or post hoc choice of a model from these dates. Any promising candidate needs independent dates and archived issue-time inputs. Document the six starts, the three dates with concurrent QUAL scores and the other three dates separately. Use the prior 24-reading minimum and original coverage rules for each scoring band.

## Results

With distinct high and low corrections, mean RMS fell from 374.49 to 373.34 µS/cm. Twenty of 231 cases worsened by more than 5%. The Port Chicago average fell from 1,854 to 1,849, but the October 18 error rose by 714. Omitting the separate harmonic correction yielded 1,778 at Port Chicago but 389 regionally.

Moving both ends together by their midpoint gave 371.98 regionally and 1,731 at Port Chicago. Shrinking a correction opposed by the latest measured trend scored 374.36. Its wrong-direction check scored 373.20. Forcing a one-day time scale gave 402.16.

On the 230 comparable gauge-only estimates the repeating tide scored 446.19. A one-cycle projection from high and low changes gave 436.88 with 148 wins against a held reading. A common projection gave 428.17 with 149 wins. Separate ends made the November Port Chicago error worse by 1,830. The common projection also had 46 regressions above 5% against the repeating tide.

## Physics

A measured range can shift because of missing samples and tidal phase as well as changing supply. At the November start both ends had moved upward over the final cycle, even though the multi-day change was downward.

## Prediction

The gauge-only projection used prior readings only. On the larger hydraulic mask the simulated concentration also sets the relative weights on the two end members. The two estimates answer different questions.

## Decision

Keep the common displacement and repeating tide as research controls. Do not propagate the most recent end changes as authoritative salt movement.

## Limitations

Percentiles measure a different sample of the tide when readings drop out. They are concentration indicators, not measurements of a particular depth or side of a channel.

The study base is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The six open, previously examined historical starts span August 19, September 3, October 3, October 18, November 2 and November 19, 2026. Retain the prior seven-day observation histories through the issue and the exact 336-hour targets, with November 19 limited to 332 hours. The first scored quarter hour follows launch. September 2026 and November have different data availability. Use only the earlier local historical snapshots. No reserved periods, 2022 profile data, competitor runs, network retrieval or solver changes.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the common displacement and repeating tide as research controls. Do not propagate the most recent end changes as authoritative salt movement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-ends-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-supply-ends-20261229.json)
