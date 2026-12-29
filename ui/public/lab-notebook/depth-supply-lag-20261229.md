# Could an earlier river pulse still be arriving at the salty end?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-lag-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The earlier flow peak could help explain the November error. Flushing on that clock hurt other dates and the estimated sign sometimes changed with the filter.

## Question

The strict filter lacks complete Dutch Slough readings, while the four-station residual fell before November 19. Could an earlier high river flow or a shorter measurement clock tell a different story?

## Method

Before joining later targets, split the six-day prelaunch history into daily residuals. Compare the nominal four-channel estimates to the three larger channels alone, a sensitivity only. Test the strict tidal filter without Dutch Slough. Compare the 72-hour harmonic residual to a trend from completed 25-hour means with no missing quarter hours at the three larger stations. Keep the original signs and identify disagreement rather than infilling missing controls.

Use two alternative tide-removal methods for gauge data with gaps. One subtracts the fitted tide then applies the 24, 24 and 25 hour filter to the residual, requiring 80% of its mass and renormalizing. The other uses a recent 25-hour average of the three larger gauges. The original four-gauge forecast remains unchanged.

Test delayed delivery at the saline ends using the earlier 72-hour outflow rather than the rise, and the first measured position of the front. One hypothesis uses a simple flushing clock for the absolute earlier throughflow. Another treats a salt discrepancy as material already in transit, releasing it only after the estimated arrival of one path volume and allowing a finite front width. Compare the earlier release and a moving salt estimate to the original positive-change forecast. Preserve timing sensitivities and report what the channel volumes actually imply.

## Measured

A missing or sign-changing discharge estimate weakens causal interpretation. Check directions on every previous launch and preserve inputs that fail. The reduced three-channel sum cannot stand in for a measured water budget.

Reject a clock overlap or unknown digest. Preserve adverse and missing results. No promotion or post hoc choice of a model from these dates. Any promising candidate needs independent dates and archived issue-time inputs. Document the six starts, the three dates with concurrent QUAL scores and the other three dates separately. Use the prior 24-reading minimum and original coverage rules for each scoring band.

## Results

At the November launch the four-station estimate fell by 231 m³/s and the weighted residual estimate by 433. Omitting Dutch Slough gave falls of 218 with the harmonic fit, 419 with the strict tidal filter and 222 with a 25-hour average. The three-station comparisons test sensitivity only. Dutch Slough gaps prevented a complete strict four-channel difference on all six starts.

On October 3 the nominal change was +92 while the weighted change was −140. On September 3 the nominal change was +142 but the shorter three-channel average gave −70. The start date does not determine direction reliably without the time convention.

Using the earlier absolute outflow reduced November Port Chicago error from 3,379 to 2,544 µS/cm, but raised the average across the six starts from 1,854 to 2,185. An arrival front delayed by one route volume gave 2,208 and current absolute flow 2,251. Across all stations these alternatives raised error from 374.49 to 385.38, 386.03 and 387.11.

## Physics

The 24, 24 and 25 hour filter looks back 36.125 hours on average. Different filters can observe different phases of the same change. A single volume clock is unlikely to describe a branching estuary.

## Prediction

Using earlier water volume is a hypothesis about arrival. The November example alone supports neither a fixed lag nor a causal claim.

## Decision

Keep the residual estimates as diagnostics. Reject the earlier-throughflow, delayed-front and current-flow replacements as general correction clocks.

## Limitations

The earlier four-gauge averages are known, the salt scores on earlier methods are known and none of these data form a new validation set. The distance to a neighboring instrument may be much shorter than the distance to a release point.

The study base is 7d2ad8bfe660f3e9c5b095b9cf7d23e50b2e7735. The six open, previously examined historical starts span August 19, September 3, October 3, October 18, November 2 and November 19, 2026. Retain the prior seven-day observation histories through the issue and the exact 336-hour targets, with November 19 limited to 332 hours. The first scored quarter hour follows launch. September 2026 and November have different data availability. Use only the earlier local historical snapshots. No reserved periods, 2022 profile data, competitor runs, network retrieval or solver changes.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the residual estimates as diagnostics. Reject the earlier-throughflow, delayed-front and current-flow replacements as general correction clocks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-supply-lag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-supply-lag-20261229.json)
