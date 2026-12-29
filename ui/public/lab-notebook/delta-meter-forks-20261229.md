# Can prior readings and tide amplitudes route a correction through the marsh, without seeing the target?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-forks-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Similarity of simulated tidal signals was more useful than water-path resistance, with uneven performance.

## Question

Channel lengths can join sites that are separated by weak exchange or different water masses. Can local tidal properties and modeled exchange distinguish a shared source from mere proximity?

## Method

Use only prior-day and forward hydraulic simulation features, never held-out meter history. Build a matrix of modeled station anomalies, modeled tidal variance and 25-hour mean differences over the first 48 hours. Independently test diffusion along native connectivity weighted by mean gross discharge, and dynamic similarity of modeled concentration and tidal time course. Use the same three-neighbor median and seven-day offset decay, compare with distance-based proxies. Evaluate the eight untouched sites first, then a leave-one-meter-out point layer for the other sites, which are still used in the underlying legacy solver.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

At withheld sites the fading three-donor resistance estimate averaged 813.3 µS/cm and won 25 of 48 against holding. Matching 48 hours of simulated signals gave 789.8 and won 28, compared with 818.7 and 23 uncorrected.

Signal matching won 12 of 15 against QUAL at about 589.8 µS/cm, yet had eight whole-run regressions above 5% at excluded sites. The constant signal estimate won 30 of 48 against holding and 10 of 15 against QUAL. Resistance with fading won 11 of 15 against QUAL.

## Physics

Matching tidal variance and phase can group similar salt regimes. Shared forecast patterns alone cannot demonstrate a causal water pathway.

## Prediction

The three-neighbor prediction is too uneven to use as a substitute at an unobserved site.

## Decision

Retain the dynamic similarity measure as a diagnostic. Reject a uniform donor correction.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-forks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-forks-20261229.json)
