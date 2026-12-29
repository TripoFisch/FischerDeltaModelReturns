# How much does a time-aware last reading help at a conductivity gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-baseline-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A recent average beat a last reading more often than the solver, but missed continuing salt changes.

## Question

Is the solver losing to persistence because a local salt swing around a slowly changing background is predictable from the previous tide?

## Method

Check archive support and compare the original hold, trailing 25-hour average, seven-day average, a same-phase replay of the last 24 hours 50 minutes and two weeks of past tidal cycles averaged by phase. Apply strict cutoffs and realistic missing-data fallbacks. Preserve signed instrument readings for validation. Align all times on the original station clock.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

The 25-hour average won 112 of 231 held-reading comparisons versus 96 for the original solver. The seven-day average won only 89. Their mean RMSEs across 233 eligible station starts were 563.27 and 597.86 µS/cm, compared with 433.93 for the solver.

Repeating the previous tidal cycle averaged 593.37 µS/cm and won 107 of 231. A fortnight of past cycles averaged 614.54 and won 74. The recent mean still cost 18.06% on average in week two relative to the solver. Only eight of 15 matched QUAL comparisons favored it.

## Physics

A single held value can capture the wrong phase of a tide. Averaging loses some phase noise at the price of losing longer-term changes.

## Prediction

Even a higher win count over holding does not establish lower overall error.

## Decision

Retain the 25-hour average as a diagnostic baseline alongside the original last reading.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-baseline-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-baseline-20261229.json)
