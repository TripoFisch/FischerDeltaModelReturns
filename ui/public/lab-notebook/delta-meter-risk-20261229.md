# Does the size of the correction reveal the risk of applying it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-risk-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Stress tests show where local estimates can be fragile even when the region improves.

## Question

Some launches lose skill from trusting a measured start. Can dependence on a single recent sample be reduced without suppressing true changes?

## Method

Compute the root mean square of recent independent daily changes over 21 days, amplitude of the forecast and last two same-phase residuals. Limit the offset by recent variation or predicted tidal amplitude. Separately shrink the offset and tidal terms by prelaunch predictability. Evaluate ±3% input stress and a raw latest-reading gap, holding all actual verification records fixed. Stress the original seven-day fade beside the new estimates.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

Limiting the correction by prior daily changes, simulated waves or recent phase agreement gave assisted errors of 414.91, 393.33 and 397.20 µS/cm. Whole-run losses above 5% numbered 16, 12 and nine, despite 13 of 15 matched wins for phase agreement.

With exclusions intact, the same limits gave 422.07, 415.91 and 413.11. All retained at least six whole-run losses above 5%. Shifting local meter histories by +3% and −3% changed the assisted seven-day estimate from 376.90 to 377.17 and 379.85. Removing only the last sample gave 376.87.

## Physics

A short history of inconsistent readings may indicate unresolved dynamics, timing, location or sensor problems. The stress levels have no calibration meaning.

## Prediction

None of the volatility controls protects all sites. The error of a particular gauge is unknown.

## Decision

Retain the stress tests and all original readings. Do not automatically discount a disagreeing meter.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-risk-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-risk-20261229.json)
