# Can moving the salt background separately from the tide beat either a stationary meter or the solver?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-background-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Fading a local meter forecast back to the hydraulic model reduced average error but left substantial local losses.

## Question

Can the transport model predict changes relative to the start more reliably than absolute conductivity?

## Method

Subtract the forecast day-one mean from each trailing or centered 25-hour model mean. Advance the 25-hour meter background by that change, then restore its prior harmonic swing. Compare a 50% transport contribution, the full anomaly, the raw first-day-corrected model with its own oscillations, and seven-day relaxation to the original model. Constrain negative readings to zero and report activations. Keep the solver trajectory fixed. These are point estimates conditional on modeled forcing, not new mass-conserving simulations.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

The seven-day return reduced mean RMSE from 433.93 to 376.90 µS/cm. It improved 197 of 233 station starts. The mean of relative changes was −18.81% and the median −17.02%. Wins against holding increased from 96 to 132 of 231. Day 14 averaged 411.83 µS/cm.

On the five better aligned sites the result won 12 of 15 comparisons at 529.91 versus 616.17 µS/cm for QUAL. The median winning margin was 28.45%, the median losing margin 8.28%. The wider panel gave 18 of 21 wins at 673.67 versus 859.41. It had access to local meter history and is a point diagnostic.

The half-strength forecast improved the holding count further to 168 but had mean error 406.22 and 60 whole-case losses over 5%. The seven-day rule lost over 5% in 25 whole cases and 209 overlapping windows, including a 52.76% whole-case loss at Port Chicago. Preserving all eight meter exclusions instead gave 401.25 µS/cm and 125 wins over holding.

## Physics

A point sensor and a modeled section can have different local levels and tidal swings even when their longer-term changes are related. The improved estimates do not correct salt fluxes.

## Prediction

The main result is a promising assisted historical comparison. The information available to the competitor may differ. No independent year was tested.

## Decision

Carry forward the two complementary hypotheses, then challenge start accuracy, fading and spatial transfer. Leave public results and solver intact.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-background-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-background-20261229.json)
