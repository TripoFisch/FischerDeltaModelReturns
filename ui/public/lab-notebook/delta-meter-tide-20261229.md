# Can a flow-meter tide calculation predict the local salt pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-tide-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Past tides help at many meters, but a fixed background is unsafe for a second week.

## Question

Does a short harmonic estimate of past tide departures transfer from river discharge to point conductivity?

## Method

Fit the same four daily and half-day components as the Freeport study using fully past 25-hour residuals, 21 and 7 days separately. Add to a recent mean. Test a seven-day attenuation, and compare against daily means and holds. Include an extended astronomical basis of 60 prior days resolving declination, shallow-water distortions and longer lunar constituents. No weather or model output enters these predictions. Require coverage and check reduced support.

## Measured

Verify a last-sample reconstruction against the existing hold. Compare by equal station-start RMSE and relative changes, MAE, bias and lost support. Require more wins against persistence, lower mean and median individual changes over the prior solver and across both weeks, no more than 5% deterioration in any supported station band, no fewer matched full-period DSM2 wins, pre-issue-only observations and out-of-window transfer before recommending use. Require at least 24 measurements for scoring. Report the legacy solver and all holds unchanged. A point estimate cannot replace a hydraulic concentration or feed the transported tracer. Investigate aggregate gains that fail the station rule as research only.

## Results

The 21-day fit won 133 of 231 held-reading comparisons and lowered average relative error by 6.03%. Mean error in measured units rose from 433.93 to 446.09 µS/cm. Week two lost 9.85% on average and the trial won nine of 15 matched QUAL comparisons.

Seven days of history led to 143 wins with mean error 446.35. The long basis yielded 125 and 464.70, and a seven-day decay gave 131 and 497.30. In 258 possible station histories the 7, 21 and 60 day fits had enough support 230, 178 and 135 times. Missing histories use the declared fallback.

With the original eight exclusions left untouched the 21-day point treatment reached 456.15 µS/cm. Synthetic oscillation, constant history and unsupported-site controls passed.

## Physics

A tide accounts for some variation around the local salt level. It cannot account for storms or a propagating salt front by itself.

## Prediction

Shorter histories reduce exclusions but offer weaker separation of close periods. These comparisons involve different histories and fallbacks.

## Decision

Keep the local tide as a component to test with a moving background. Do not use alone.

## Limitations

Six reused 2026 starts from August 19 to November 19. CDEC timestamps in the original snapshots and the existing paired panels. No assessment of actual reporting delay. Use each meter only in the meter-specific trials, identify the eight previously excluded sites separately as assisted and report the score on unchanged exclusions. No access to protected challenge cases. QUAL supported at three issues and five better matched or seven nominal locations in historical replay only. No correction for multiple comparisons. All trials are developmental.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-tide-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-tide-20261229.json)
