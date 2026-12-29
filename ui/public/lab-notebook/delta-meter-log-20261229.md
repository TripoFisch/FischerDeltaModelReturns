# Does nonlinear mixing at a salt front make clock-time estimates fail?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-log-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Nonlinear transformations did not explain the missing forecast skill.

## Question

An abrupt salty pulse can occupy a small share of each tide. Do multiplicative or square-root departures retain the shape and stay nonnegative?

## Method

Apply the 21-day harmonic method to the square root and log of one plus conductivity. On inversion compare a recent-mean-preserving scale against direct inversion. Contrast with the same linear calculation. Preserve weak and zero measurements and report sign and extreme changes.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

Square-root and logarithmic departures averaged 449.55 and 458.72 µS/cm, or 445.94 and 454.20 with mean restoration. The 21-day linear version averaged 446.09 and the solver 433.93.

The four alternatives won 131–133 of 231 against a held reading and nine of 15 against matched QUAL. Week-two mean relative losses ranged from 9.46% to 10.63%.

## Physics

A skewed conductivity cycle is compatible with salt pulses. Transforming its amplitude cannot move the underlying front.

## Prediction

The smallest measured-unit gain against the linear candidate was only about 0.15 µS/cm, leaving many local regressions.

## Decision

Reject the transformed stationary alternatives.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-log-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-log-20261229.json)
