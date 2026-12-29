# Can we reduce spurious countercurrents without losing the turns that matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-prediction-opposed-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Reducing predicted shear cut false alarms. None of the four alternatives preserved true detections and timing in both survey groups.

## Question

The longer lunar fit identified all eligible Hudson turns but increased false opposing flow alarms at two Bay sites. Does the shear have to be as complex as the mean current?

## Method

Keep the same 28-day seven-frequency prediction of section mean everywhere. Use three portable alternative vertical structures. First estimate the lower anomaly from earlier section speed, acceleration and a constant residual, imposing the opposite anomaly above. Then add a one-hour causal memory of speed as in the earlier stress study. For a third hypothesis, keep only the four major frequencies and the mean of the shear signal. Also test the common signed part of the separate shear estimates as a deliberately conservative alternative. All training ends before the forecast. No station or season rule. Test the 27 earlier USGS periods and all four NOAA profiles as reused data. Never open 2023.

## Measured

Check identical means, paired layer errors, flood and ebb timing including misses, opposed-flow hits and false alarms at the two-centimetre threshold, day 14, all 31 station periods. Require reduction in false alarms without losing true detections, no increase in missed reversals or their timing penalty, lower mean error and no >5% local loss. Report all methods unchanged. Test issue support and no access to future drivers.

## Results

At 15-minute instruments, agreement among all four estimates reduced false opposing samples from 633 to 342 but true detections fell from 269 to 148. The four-frequency shear gave 563 false and 235 true. The speed and acceleration rule gave 486 false and 189 true.

The one-hour memory response lowered the 15-minute group mean error from 0.13654 to 0.1363 m/s. It found 238 opposing samples and missed 36 turns versus 31 for the original lunar method.

At the six-minute stations that same memory treatment improved detections from 263 to 273, reduced false alarms from 357 to 320 and reduced missed turns from eight to four. Day 14 changed from 0.1413 to 0.1420 m/s.

## Physics

All alternatives conserved the predicted column mean exactly within 10⁻¹² m/s. They differed in the timing and size of the shear signal. Limiting shear improved specificity at a cost in sensitivity.

## Prediction

The hour of memory helped the six-minute instruments more than the 15-minute ones. Different stations and different sampling intervals are confounded.

## Decision

Keep the reference. Test the effect of sampling interval on the same instruments before adding a response tied to the recording cadence.

## Limitations

The same times informed prior model choices. The variation between the two groups cannot be attributed to sample cadence alone.

All these current windows have been examined. Upper and lower velocity estimates are from a single instrument and refer to halves of its usable depth bins. Correct classification of a six-minute or 15-minute measurement is sensitive to instrument direction and temporal resolution. Counts from those two sampling rates remain separate.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-prediction-opposed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-prediction-opposed-20261229.json)
