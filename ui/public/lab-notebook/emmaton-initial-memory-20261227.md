# Does a one-time salinity update change the Emmaton tide or only the background level?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-initial-memory-20261227.html) · Delta salinity · 2026-12-27 · completed

The one-time update mostly changed daily concentration in week two. Changes within the day never accounted for half the squared difference at Emmaton.

## Question

How much of the local change between free and initialized records is in the within-day oscillation, and does it outlast the first week?

## Method

Compare the free and initialized signals at the reference and exact map locations on matched days at Emmaton, Antioch and Port Chicago. Split their pointwise difference into a daily mean and within-day deviations. Compare early and late week and the original lead groups. Use the original observations only for verification.

## Measured

Report RMS and share of squared change from daily means and within-day variation, signed mean, and daily and within-day error before and after. A persistent change to tidal variation would require within-day deviations to explain over half the squared change in week two in at least three events with RMS change above 10 µS/cm. Highlight any daily gain accompanied by worse within-day skill.

## Results

The one-time update mostly changed daily concentration in week two. Changes within the day never accounted for half the squared difference at Emmaton.

Daily means accounted for 81%, 91%, 98% and 79% of the change at the junction and 87%, 94%, 99% and 84% at the projected position. Overall week-two changes at the junction were 168, 346, 100 and 45 µS/cm RMS.

At Antioch the daily errors dropped in October and early November while within-day RMS rose from 514 to 517 and from 830 to 858 µS/cm. Port Chicago had no supported second week in the storm.

## Physics

The salt inventory can influence the mean for many days without fixing tidal variability.

## Prediction

At Emmaton the initialized run reduced full-period daily and within-day error against the free model, even though the tidal peaks are still early.

## Decision

Keep the two errors separate. The findings do not support increasing the initial correction to fix phase.

## Limitations

These are reused development periods with revised readings and some known historical boundaries. They cannot establish issued forecast skill. There is no matched new two-week DSM2 comparison.

The difference is between the published free and once-initialized runs. These are not the current local shadow solver starts.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the two errors separate. The findings do not support increasing the initial correction to fix phase.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-initial-memory-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-initial-memory-20261227.json)
