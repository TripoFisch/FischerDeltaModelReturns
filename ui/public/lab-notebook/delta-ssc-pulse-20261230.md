# Can a single turbidity reading change our sediment verdict?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ssc-pulse-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

One Rio Vista observation on November 10 accounted for 91% of its squared error. The observation was kept. A sensitivity calculation reversed that site's ranking against holding the last reading.

## Question

Did one or several short-lived sensor excursions drive the large sediment errors, and would the model comparison change without them?

## Method

Examine the same open November 2 and November 19 development periods. Preserve every original score. Separately identify isolated readings, leave out the largest squared discrepancy once and check whether the model's comparison changes.

## Measured

Check neighboring evidence at the gauge's actual cadence, the share of squared error at the most influential point, and whether the held reading or the tide-dependent source wins after the sensitivity test.

## Results

The CDEC Rio Vista hourly values at 20:00, 21:00 and 22:00 UTC on November 10 were 3.16, 395.6 and 4.00 NTU. The fixed conversion gives 5.95, 361.13 and 7.27 mg/L. The model gave 5.15 mg/L at the middle hour. That hour accounts for 91.34% of the model's squared error at this station.

Counting every reading, the November 2 replay missed by 20.32 mg/L at Rio Vista, compared with 20.12 for holding the last reading. Removing that single hour as a sensitivity gave 5.99 versus 6.20 mg/L. Omitting all eight isolated excursions identified by the six-scale sensitivity gave 2.55 versus 3.34 mg/L.

At Old River at Highway 4 on November 20 at 07:30 UTC the inferred concentration rose from 15.34 to 104.95 mg/L and returned to 25.30. This point accounted for 19.6% of the squared error. Removing it reduced the model RMSE from 6.38 to 5.73 mg/L. The model remained closer than holding. Only Rio Vista on November 2 switched ranking among these nine site-periods.

## Physics

A single sample can dominate a squared-error metric. The model cannot distinguish sensor failure from a real short pulse.

## Prediction

Both full and sensitivity scores are informative. The official comparison here retains all usable observations.

## Decision

Keep the influence diagnostic and all original observations. Treat the Rio Vista ranking as fragile. Seek corroborating measurements before attributing the pulse to instrumentation or changing the model.

## Limitations

A short local pulse, an instrument fault and a mismatch between a point sensor and whole-channel storage can all cause an isolated residual. The original records do not identify the cause. No observation was deleted or replaced. The sensitivity threshold is an analysis choice, not a sensor specification.

The November 2 and November 19 reconstructions have overlapping model assumptions and revised inputs. Three- and twelve-scale sensitivity counts are included alongside the principal six-scale check.

## Reproduction

Use pulse.py with the November 2 reconstruction, the pinned archived observation store and the matched evidence folder. It verifies the original scores before making any sensitivity comparison.

## Record history

- 2026-12-30 · Saw high RMSE at Rio Vista and Old River relative to bias. Registered the consistency check before investigating individual observations.
- 2026-12-30 · Reproduced the original scores and retained all exposure to the large residuals in headline results. Recorded the leave-one-out and three sensitivity scales.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ssc-pulse-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ssc-pulse-20261230.json)
