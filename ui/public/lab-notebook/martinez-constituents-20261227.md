# Can a short record of tidal harmonics carry the salt forecast farther?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-constituents-20261227.html) · Delta salinity · 2026-12-27 · completed

The harmonic model cut Martinez RMS error from 4,166 to 2,362 µS/cm. Inland daily error increased from 747.5 to 827.8.

## Question

Can a harmonic estimate preserve incoming salt variation better than the fixed mean and a repeated lunar day?

## Method

Use exactly the November 19 control and targets of martinez-tidal-return. Fit an intercept, linear background trend and sine and cosine components at M2 (12.4206 h) and K1 (23.9345 h) to the final seven complete days of hourly preissue Martinez boundary values. Extrapolate only the two harmonics around the observed final 25-hour mean, with a nonnegative floor. Hold each forecast hour on the five-minute model clock. The linear trend is a nuisance term only.

## Measured

Compare control and candidate MAE at all 58 eligible station-days, paired boundary RMSE at MRZ, full and partial horizons, stations, 1–2, 3–5, 6–10, 11–14 and 14 day leads, free run, initialized run, mass budgets and flood transport. Compare a preissue hold and tide repeat on the same support. No parameter selection from the results.

## Results

The harmonic model cut Martinez RMS error from 4,166 to 2,362 µS/cm. Inland daily error increased from 747.5 to 827.8.

Port Chicago worsened by 51%. Days 6–10 improved. Both earlier and later leads worsened.

## Physics

The seven-day fit improved concentration at the gauge but delivered less salt during incoming flow. The difference was accounted for by transport.

## Prediction

The boundary test passed. The downstream non-regression checks failed.

## Decision

Reject direct substitution. Investigate the phase and depth of the entering water.

## Limitations

Historical inputs and revisions, one sparse 332-hour event and no matched DSM2 predictions on these exact timestamps.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject direct substitution. Investigate the phase and depth of the entering water.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-constituents-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-constituents-20261227.json)
