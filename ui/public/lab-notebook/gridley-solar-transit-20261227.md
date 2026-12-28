# Can the daily heating pattern improve the Feather travel estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-solar-transit-20261227.html) · River budgets and transport · 2026-12-27 · completed

At 4.5 hours a daily heating wave raised Gridley temperature RMS error from 0.164 to 0.183 °C against yesterday’s change along the reach.

## Question

Does fitting a week of reach heating reduce Gridley errors compared with repeating yesterday’s heating?

## Method

Use the historical Feather thermometers from the prior November 1 through December 3 08 UTC study. Preserve Thermalito’s 4.5-hour travel time. Fit only the 24-hour oscillation, intercept and nuisance slope of observed Gridley minus lagged source temperature on the previous seven days through issue. Carry the already observed release change forward and add only the fitted solar change. No tidal terms in this upstream comparison.

## Measured

Compare Gridley targets at 1, 2, 3, 4 and 4.5 hours with holding, carrying the release alone, and repeating the earlier same-hour reach change. Separate day, night and the two periods split on November 17 UTC. Report both MAE and RMS and exact pair counts.

## Results

At 4.5 hours a daily heating wave raised Gridley temperature RMS error from 0.164 to 0.183 °C against yesterday’s change along the reach.

It improved at night but missed more in daytime on the same 1,137 targets.

## Physics

Carrying the release signal helps. A smooth daily pattern misses timing along the reach.

## Prediction

Both absolute and RMS errors rose at the full travel time.

## Decision

Reject the daily-only substitution.

## Limitations

Travel time is assumed. The two chronological groups are from one historical event without verified issue-time receipts or a matched competitor.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the daily-only substitution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-solar-transit-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-solar-transit-20261227.json)
