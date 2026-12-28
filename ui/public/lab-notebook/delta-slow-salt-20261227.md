# Can a slower change in background salt keep the tidal swings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-slow-salt-20261227.html) · Delta salinity · 2026-12-27 · completed

Moving the average salt level halfway toward the last reading improved 21 of 25 stations, but four worsened by more than 5%. The candidate lost three comparisons it had won against DSM2.

## Question

Where a recent reading is available, does reducing drift in the predicted background improve salt forecasts without flattening the tide?

## Method

Use the archived thirtyfirst comparison from hours 6–119. Keep every hourly anomaly, halve the difference between the model window mean and the captured last reading. No fit, no new gauge offsets. Test against unmodified promoted estimates, DSM2 and holding still.

## Measured

Per station and start group compare paired RMSE in native units, mean bias, paired counts, floor hits and individual harms. Separate conductivity from salinity.

## Results

Moving the average salt level halfway toward the last reading improved 21 of 25 stations, but four worsened by more than 5%. The candidate lost three comparisons it had won against DSM2.

The retrospective test kept 55,896 matched hours from hours 6 to 119. It excluded 8,920 hours in incomplete blocks and 13,632 with missing or inconsistent last readings. No negative result had to be set to zero. The small recent group had no qualifying blocks.

The candidate improved 18 of 25 sites in the first starts, 23 in the late starts, 21 in the gap starts and 18 in the evening starts. Pooled station wins over holding steady rose from 6 to 10. Wins over DSM2 fell from 25 to 22.

Error at Antioch rose from 1,235.73 to 1,527.37 µS/cm. FAL, GLC and Mossdale also broke the damage limit.

## Physics

Shifting the mean preserves the estimated tidal oscillation but cannot tell which phase the last reading represents.

## Prediction

The matched replay shows local gains and large losses. It is a shorter, more selective test than the issued 14-day comparison.

## Decision

Reject this change. Test whether the last reading lies outside the tidal range before shifting a forecast.

## Limitations

These archived blocks were selected for complete matches. They do not constitute a fresh forecast trial. No measured target was used in the correction.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject this change. Test whether the last reading lies outside the tidal range before shifting a forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-slow-salt-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-slow-salt-20261227.json)
