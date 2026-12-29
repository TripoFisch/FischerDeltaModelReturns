# Can abrupt single readings be detected while preserving real tide reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-freshread-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A five-sample check protects against a single damaged observation, with some cost on intact data.

## Question

Even an instrument without quality flags can report an isolated stale or spurious value.

## Method

Inject one isolated final observation at zero or double, omit just that reading, or shift an entire final six hours by +3%. Compare ordinary mobile against a trailing five-sample local linear extrapolation with median residual clipping, time-limited range protection and a conditional gate. Use the true earlier values in the baseline and unchanged postlaunch comparator. Retain genuine low observations and off-phase tests as separate rows.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

The unprotected reading blend scored 407.07 µS/cm. Forcing only the last input to zero or double gave 926.3 or 858.9. The checked blend gave 410.8 on intact data, 413.4 at zero and 407.8 when doubled.

Omitting the most recent reading instead gave 404.8 without screening and 410.5 with screening. A six-hour scale shift gave 403.0 and 406.3. The forecast targets remained the original readings.

## Physics

A short fit can recognize an isolated jump but cannot tell a real shutoff from a sensor fault without additional observations.

## Prediction

The damage tests establish sensitivity only. They do not label individual readings erroneous.

## Decision

Keep this as an input robustness test. Do not delete gauge readings.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-freshread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-freshread-20261229.json)
