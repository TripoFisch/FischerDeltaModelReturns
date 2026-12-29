# Can the two ends of the tidal salt swing move separately?

Can a moving freshwater edge or retreating salt supply be detected before launch from the high-salt and low-salt parts of earlier tides?

## Method

Test a two-endmember interpretation at every supported gauge. Compare the last 25 hours of upper and lower observed salt with the first 25 simulated hours using 10th and 90th percentiles and at least 75 earlier finite readings. Interpolate the end corrections according to each simulated position in that first-cycle range, bounded to the end values. Require the initial range to exceed tolerances. Retain the tidal adjustment as a separate control and test dropping it to avoid double counting. Use the same five-day and graph-only clocks, one-cycle and simple uniform end corrections.

An alternative uses the previous 25-hour change at the fresh and salty ends to damp a stale offset. At either end shrink only changes opposed by the closing trend, capped at zero without reversing sign. Include an alternative sensitive only to a disagreement in direction between the two levels and a wrong-direction check. A separate history-only approach uses the two observed prior endpoints to move a purely astronomical prediction by a bounded single extra cycle, with no later hydraulic state.

Compare against earlier estimates at the whole network, matched gauges and Port Chicago. Include meter-only support, first five days, week two and final day. Stress cutoff delay and ±3% training scale. Preserve gains and losses. No validation-based retuning.

## Criteria

Require gains across dates, locations, controls and delays. Diagnose whether high or low salt has more persistent error. Separate conditional replay from station-only estimates.

Reject a clock overlap or unknown digest. Preserve adverse and missing results. No promotion or post hoc choice of a model from these dates. Any promising candidate needs independent dates and archived issue-time inputs. Document the six starts, the three dates with concurrent QUAL scores and the other three dates separately. Use the prior 24-reading minimum and original coverage rules for each scoring band.

## Calendar and limits

The study base is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The six open, previously examined historical starts span August 19, September 3, October 3, October 18, November 2 and November 19, 2026. Retain the prior seven-day observation histories through the issue and the exact 336-hour targets, with November 19 limited to 332 hours. The first scored quarter hour follows launch. September 2026 and November have different data availability. Use only the earlier local historical snapshots. No reserved periods, 2022 profile data, competitor runs, network retrieval or solver changes.

Percentiles measure a different sample of the tide when readings drop out. They are concentration indicators, not measurements of a particular depth or side of a channel.
