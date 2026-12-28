# Do tidal forecasts help outside one storm?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-tidal-hindcasts-20261227.html) · Delta salinity · 2026-12-27 · completed

Across 99 historical starts, the two-frequency prediction reduced Martinez RMS error from 4,511 to 3,182 µS/cm compared with holding the 25-hour mean.

## Question

Do the two physically defined Martinez predictions work across different tides when no inland score is used to choose the clock?

## Method

Use the original, previously published martinez_filtering/evidence.tar.gz archive. Check file and member digests. Use the hourly gauge input series at midnight UTC issue times every day with seven preceding days and a full 14-day horizon inside the archived measured period. Require 90% of hourly history available and a reading at issue. Never fill with postissue information. Score only measured targets, keeping individual horizons and admitting missing observations. If raw support is absent, document it and stop.

## Measured

Compare last known reading, mean over 25 observed hours, last lunar-day repeat and the fixed M2/K1 model of martinez-constituents. Record 1–14 day paired errors, first 72 hours, days 4–7 and 8–14, bias, absolute error and RMS, earlier/later starts and per-origin losses. Fit no new parameters. Compare all models on identical observations. Score the original inputs at their native reported hours.

## Results

Across 99 historical starts, the two-frequency prediction reduced Martinez RMS error from 4,511 to 3,182 µS/cm compared with holding the 25-hour mean.

Repeating the last lunar day was stronger over the first 72 hours, but lost to the mean across 58 of the full windows.

## Physics

The lunar-day return preserves a single tide. A harmonic fit can keep the diurnal and semidiurnal cycles separate.

## Prediction

The harmonic model passed both horizon checks for this instrument. These 33,238 comparisons include just 2,686 distinct target hours.

## Decision

Retain the two-frequency model for boundary research only.

## Limitations

Historical sensor revisions, shared tides and preliminary quality flags limit inference. No independent agency prediction on this exact record.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the two-frequency model for boundary research only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-tidal-hindcasts-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-tidal-hindcasts-20261227.json)
