# Will the earlier performance check survive a damaged last reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-guardedhold-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A protected last reading keeps most of the average improvement but leaves too many losses.

## Question

A conditional historical blend had lower error than an unconditional blend. It may still propagate instrument damage.

## Method

Freeze a robust five-input local slope check on the latest value. Compare replacing just the last value before the fit, before recent validation, excluding the flagged point from the whole analysis and using a trailing-hour median. Include dropped and doubled readings, no newest point, clock and scale, the eight omitted gauges and September 18. Preserve both benefits and harm from deliberate corruption.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

Replacing before fitting or only at the readout gave 403.51 µS/cm across the 233 core periods. Dropping the flagged point gave 403.60 and using the trailing median 404.45.

The protected version beat holding at 121 sites and dates, DSM2 at 18 of 21 pairs, but still lost by over 5% in 182 station periods across the seven windows. The separate September launch gave 449.17 with four full-period losses above the threshold.

## Physics

A robust local estimator can protect against an isolated input without resolving the age of incoming water.

## Prediction

The unrestricted blend is still too fragile across reference stations.

## Decision

Do not adopt a permanent point bias.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-guardedhold-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-guardedhold-20261229.json)
