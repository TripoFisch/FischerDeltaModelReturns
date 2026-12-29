# Can a tide forecast turn itself off where the salt swings are unpredictable?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-coherence-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Earlier agreement did not protect against changes in the salt background.

## Question

Can a second prelaunch test separate a real tidal signal from noise or a change in sensor?

## Method

Predict the final seven days before issue using the previous 21-day harmonic estimate. Compare with zero on the same supported centered anomalies. Test an on-off switch and attenuation using the fraction of prelaunch variance explained. Repeat using two earlier seven-day blocks for agreement. Otherwise use a slowly varying background alone. Never use a negative skill weight.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

Testing an on-off gate, a continuous weight and two earlier agreement periods yielded 134, 135 and 134 wins over 231 holds. Mean station error was 446.36, 453.54 and 446.70 µS/cm.

All three won nine of 15 tighter QUAL comparisons. Each lost over 9% on average relative to the solver in week two. More than 550 station windows exceeded the 5% rule in every variant.

## Physics

Earlier harmonic agreement tests regularity of the tide. It is less informative about a shift in the water mass.

## Prediction

The gates did little to improve on a stationary harmonic estimate.

## Decision

Reject these switches as sufficient protection for a fixed-background forecast.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-coherence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-coherence-20261229.json)
