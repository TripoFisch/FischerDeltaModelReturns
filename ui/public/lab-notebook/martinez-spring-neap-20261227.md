# Resolve spring and neap tides in the western salt forecast

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-spring-neap-20261227.html) · Delta salinity · 2026-12-27 · completed

Resolving four tidal components cut full-period RMS error from 3,124 to 2,560 µS/cm on 78 common starts. Error fell from 3,110 to 2,193 over the first three days.

## Question

Does observing two fortnightly tidal envelopes improve the forecast by separating nearby solar and lunar periods?

## Method

Compare the fixed seven-day M2/K1 rule with an hourly regression over 28 days containing M2, S2, K1 and O1. Resolve dominant spring–neap interference without fitting a new frequency. Keep the linear nuisance slope and project the harmonic anomaly about the final 25-hour mean. Require 90% measured hourly support, no gap longer than six hours, reading at issue, a full 14 days available and identical targets for both. No information after origin. Compare both holds.

## Measured

Use the same midnight UTC issue design on all eligible recorded hours of the martinez_filtering hourly archive. Report root mean square and absolute errors for the full 14 days, days 1–3, 4–7, 8–14, individual days, early and late issues. Count losses per issue. Include component reconstruction, source clock and nonnegative concentration checks.

## Results

Resolving four tidal components cut full-period RMS error from 3,124 to 2,560 µS/cm on 78 common starts. Error fell from 3,110 to 2,193 over the first three days.

The longer fit did not lose a full-period comparison at any start. The reduction on days 8–14 was smaller, from 2,967 to 2,701.

## Physics

Two fortnightly envelopes help distinguish the solar and lunar cycles. A synthetic record verified the frequency and timestamp conventions.

## Prediction

The 26,182 pairs share 2,182 measured times. This meets the development gate at the station.

## Decision

Advance to a controlled transport experiment. Keep current solver settings unchanged.

## Limitations

The interval overlaps the earlier analysis. Both history length and constituent count change. Forecast input quality and downstream skill are still unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Advance to a controlled transport experiment. Keep current solver settings unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-spring-neap-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-spring-neap-20261227.json)
