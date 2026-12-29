# Is there a single decay time for gauge information?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-timing-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A fast return to the water model protects more stations but forfeits much of the improvement.

## Question

A week-long fade worked better than carrying the full background or tide. Should the estimator keep one of those components for longer?

## Method

Separate the departure of the 25-hour model mean from the initial reading, the local tidal cycle relative to the modeled cycle and the background trend. Test one-day and two-week decay together, then the four combinations of 2-day versus 7-day decay of the background offset and tidal discrepancy. Preserve a zero-gain and the exact original week-long decay as controls. Keep 8 station exclusions. No coefficient is chosen per station. Run a separate estimate with station assistance everywhere.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

With all sites assisted, one, two, seven and fourteen days of memory gave mean RMSE of 420.62, 410.31, 376.90 and 369.20 µS/cm. Whole-run losses over 5% numbered 4, 5, 25 and 38. Holding steady lost 103, 109, 132 and 147 of 231 times.

Leaving the eight exclusions untouched, these errors were 425.34, 419.00, 401.25 and 400.06. Even the shortest memory lost by over 5% at two whole runs. Short tidal memory with a long offset produced 405.27, versus 415.09 with long tidal memory and a short offset.

The zero control reproduced the solver and the paired seven-day terms reproduced the earlier seven-day rule.

## Physics

A mean difference carries more of the average benefit than extending the estimated local oscillation.

## Prediction

A fixed decay time leaves large local regressions. Having the lowest error on average gives no protection at the worst sites.

## Decision

Keep the separate terms for diagnosis. Reject a single decay schedule for every gauge.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-timing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-timing-20261229.json)
