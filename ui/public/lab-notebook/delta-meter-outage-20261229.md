# What survives a real reporting outage or a missing local meter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-outage-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The week-long point correction survived delayed readings on average but still failed local checks.

## Question

The seven-day return toward the hydraulic solver reduced average point error but used data at the very sites it predicted. Is that gain robust to delayed or absent readings?

## Method

Compare the same four point bridges with no data at any of the original eight excluded sites, then use local estimates with 1, 6 and 24 hours missing everywhere. Repeat the latter with excluded sites unchanged. Keep the legacy hold primary and a separately calculated last available hold for each delayed trial. Check the independent late November stations as additional vetoes. Forecast clocks do not change.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

With all sites assisted, whole-run mean RMSE was 376.90 µS/cm against 433.93 for the solver. Delaying the local meter by one, six or 24 hours yielded 377.27, 380.85 and 384.83. Wins over the corresponding available reading were 131, 129 and 129, compared with 132 from immediate data.

Preserving all eight exclusions gave 401.25 µS/cm without delays and 401.66, 403.65 and 406.88 with the same delays. The immediate guarded method beat persistence 125 times in 231 but lost by over 5% against the solver on 19 of 233 whole runs. The other guarded methods had 48 to 50 such losses.

## Physics

Latency shifts a sampled tide. The physical forecast and verified observations remain identical for a delay in the extra point layer.

## Prediction

Mean errors tolerate these delays better than individual locations do.

## Decision

Keep both holding controls. Withhold operational use.

## Limitations

Only the extra point data were delayed. This does not simulate an outage in the entire initialization network.

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-outage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-outage-20261229.json)
