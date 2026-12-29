# Can a measured freshwater pulse shorten the life of a salt correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-displacement-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Flushing a positive salt offset when measured outflow rose gave a higher mean error. The November event received no correction from this rule.

## Question

Does a flow change observed before launch flush the initial salt error faster than the travel estimate allows?

## Method

Freeze the earlier travel estimate and the earlier five-day offset plus tide. Add one change at nominal saline ends. Use the sum of the four channel residuals over the preceding 72 hours minus the preceding 72 hours. Under a rise, relax a positive initial offset exponentially over the time required to replace one path volume. The original controls remain when the estimate is missing. Do not relax a negative offset in response to rising outflow.

Use the nearest qualifying fresher gauge on the prior channel graph. Compute absolute storage along that path from channel width, length and the reference bed including partial channels at gauges. Keep only valid geometries and their source hashes. Include a negative sign control and a multiplier of two and one-half for uncertain path volume. Compare a constant throughflow clock, a clock acting on the extra retained part only and an independent moving-front alternative which displaces the previous salinity contrast according to the fraction of water changed, without selecting a station.

Retain all hydraulic station calculations on identical held and complete masks and the earlier raw, five-day, persistent, earlier tide, product and last-reading controls. Preserve the three earlier QUAL dates only. Compare the nominal, strictly earlier, six-hour and day-old observations. Do not alter forcing or score missing gauges.

## Measured

Require a lower RMS on all six starts, improvement at Port Chicago, no material deterioration at the other stations or in week two, and physical support for the flow direction. Give magnitudes and baselines, not just counts.

Reject a clock overlap or unknown digest. Preserve adverse and missing results. No promotion or post hoc choice of a model from these dates. Any promising candidate needs independent dates and archived issue-time inputs. Document the six starts, the three dates with concurrent QUAL scores and the other three dates separately. Use the prior 24-reading minimum and original coverage rules for each scoring band.

## Results

The registered rise-driven release scored 378.50 µS/cm against 374.49 for the original travel estimate across 231 station periods. One case improved and six deteriorated by over 5%. Port Chicago rose from 1,854 to 1,986. The earlier 21 QUAL comparisons still all favored the adjusted estimate but the mean there rose from 584 to 616.

Halving the volume gave 381.42 and doubling it gave 376.46. Relaxing only the extra retained fraction gave 376.98. A deliberately reversed sign gave 374.17, another reason to doubt the mechanism. Moving the entire prior salt contrast with the anomaly gave 431.37.

An earlier six-hour cutoff gave 375.58 versus 375.53 for its control. With a day of data withheld the pulse scored 375.66 versus 375.78. None establishes a reliable advantage.

## Physics

Net four-channel flow is distributed across several routes. Giving all excess flow to a single measured branch can move too much salt in either direction. The volume estimates are based on nominal mapped geometry.

## Prediction

The hydraulic field includes retrospective forcing. This is a comparison of station adjustments under historical conditions.

## Decision

Reject direct delivery of the whole anomaly to an individual branch. Do not adopt the opposite sign from these historical dates.

## Limitations

Assigning a net Delta pulse to one route bounds the response. It need not be the true local fraction or speed. A station adjustment supplies neither conserved tracer transport nor a hydraulically revised field.

The study base is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The six open, previously examined historical starts span August 19, September 3, October 3, October 18, November 2 and November 19, 2026. Retain the prior seven-day observation histories through the issue and the exact 336-hour targets, with November 19 limited to 332 hours. The first scored quarter hour follows launch. September 2026 and November have different data availability. Use only the earlier local historical snapshots. No reserved periods, 2022 profile data, competitor runs, network retrieval or solver changes.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject direct delivery of the whole anomaly to an individual branch. Do not adopt the opposite sign from these historical dates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-displacement-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-supply-displacement-20261229.json)
