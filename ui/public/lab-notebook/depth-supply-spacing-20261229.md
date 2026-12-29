# Did an hourly instrument change the inferred size of the estuary?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-spacing-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Mallard Island supplied 23 readings in 23 hours near the November launch. Counting quarter hours had excluded a useful hourly source.

## Question

An hourly-looking Mallard Island record at the November launch had only 23 of 100 closing samples. Did the quarter-hour coverage rule change the path, and does correcting cadence help forecasts?

## Method

Inspect the exact earlier timestamps and miss pattern at Mallard Island and every other site. Keep the existing requirement for 126 hours, nonconstant data, rank and last reading within three hours. Only reconsider sites that the closing 75-of-100 test excluded. Require at least 20 represented hours out of 25, maximum gap of three hours, a reading in the first and last three hours and a median spacing of 45 to 60 minutes for an hourly route. Never manufacture verification readings.

Give all occupied hours equal weight for a station's closing mean and compare its model at the same sampled clock. Extend only the previous set of possible graph donors first. Then independently permit the station itself to receive a correction. Verify exact recovery of the prior graph formula when the old mask is retained. Report which stations actually gain support, vary the minimum from 20 to 23 hours, and require full hours as a negative check.

One alternative at technically valid saline ends is to use the shorter route for the earlier-throughflow clock. Another treats previously missing donor data as a reason to keep the original offset until support is complete. Score each on the previous station masks, retaining positive and negative results. A geometry correction alone should not imply an improvement to a model equation.

## Measured

Require genuine hourly clock support and lower out-of-sample error across launches before recommending a change. Compare route volumes, action counts and propagation. No validation-only interpolation or substitution for missing stations.

Reject a clock overlap or unknown digest. Preserve adverse and missing results. No promotion or post hoc choice of a model from these dates. Any promising candidate needs independent dates and archived issue-time inputs. Document the six starts, the three dates with concurrent QUAL scores and the other three dates separately. Use the prior 24-reading minimum and original coverage rules for each scoring band.

## Results

Twelve gauges passed the additional hourly test on November 19. The other five launches had no new eligible stations. At Mallard the median gap was 60 minutes, the largest two hours. The final cycle averaged 10,109 µS/cm with an offset of 34 against the hydraulic model at those same sampling times.

The nearest qualifying fresher neighbor for Port Chicago reverted from Collinsville to Mallard. The path volume changed from 289.81 to 146.40 million m³. The original salt-edge formula did not use that volume and its Port Chicago estimate stayed fixed. On the experimental earlier-flow clock the November error improved from 2,544 to 2,328 but six-date performance remained worse than the prior estimate.

Using recovered hourly observations as donors alone improved the regional mean from 374.49 to 374.42. Changing the offset at the hourly gauges as well gave 373.45 with 16 wins and one loss above 5%. Requiring 23 or all 25 occupied hours gave 373.65 in both cases. The hourly treatment led to two week-two regressions over 5%.

## Physics

A 75-of-100 reading rule can screen out an almost complete hourly series. Real time coverage is the better quantity to audit. The data do not tell us why the archive changed reporting frequency.

## Prediction

Only one of six launches tested the new branch of the algorithm. We have little evidence about routine hourly service, sensor fouling or other dates.

## Decision

Recommend an independent cadence audit. Keep the present model unchanged and preserve both the hourly and quarter-hour controls.

## Limitations

This follow-up was prompted by the previous support failure. A partial-cycle estimate cannot replace a measured salt flux.

The study base is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The six open, previously examined historical starts span August 19, September 3, October 3, October 18, November 2 and November 19, 2026. Retain the prior seven-day observation histories through the issue and the exact 336-hour targets, with November 19 limited to 332 hours. The first scored quarter hour follows launch. September 2026 and November have different data availability. Use only the earlier local historical snapshots. No reserved periods, 2022 profile data, competitor runs, network retrieval or solver changes.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Recommend an independent cadence audit. Keep the present model unchanged and preserve both the hourly and quarter-hour controls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-spacing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-supply-spacing-20261229.json)
