# Does using an average over the first day borrow information that would never be available at forecast launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-relative-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A bounded ratio improved the average modestly and left the worst regressions unresolved.

## Question

The model's first 24-hour mean is available in a forecast, but these replays include later revised input. Can an estimate that uses only the first predicted moment or an independent forecast qualify?

## Method

Build three alternatives. Use the model's first 15-minute prediction and the meter's projected tide at that time to infer the bias, then a full first tidal cycle instead of the first civil day, and a bounded anomaly defined by the log ratio relative to the model opening mean. Test whether the new rule changes the prediction bias and late lead losses. Keep the smoothing times fixed and preserve original gauge exclusions separately.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

With all sites available, matching the first output gave 380.59 µS/cm, a full 25-hour cycle 376.62 and a bounded ratio 374.68. The original day gave 376.90. Wins against the held reading were 128, 131 and 130, versus 132.

With exclusions intact the three errors were 404.19, 401.06 and 399.85 µS/cm, versus 401.25. All three still had 18 or 19 whole comparisons more than 5% worse than the underlying model.

## Physics

A ratio scales a change with the predicted salinity background. It can confound physical dilution with an error in the meter level.

## Prediction

The average difference between the day and tidal-cycle references is small relative to station losses.

## Decision

Retain the unmodified solver at unobserved sites. Reject switching to the ratio on this evidence.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-relative-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-relative-20261229.json)
