# Why does the salt forecast miss at Antioch and Jersey Point?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/antioch-branch-errors-20261227.html) · Delta salinity · 2026-12-27 · completed

After the initial update Antioch beat holding in one of four periods. Jersey Point beat it in all four.

## Question

Are the conductivity errors at Antioch and Jersey Point mostly from the daily level, tidal fluctuations or the starting inventory? How do they compare with Emmaton and Collinsville?

## Method

Reproduce the four paired solutions and record the previously unavailable free and initialized concentrations at quarter-hour gauges. Decompose squared error into daily bias and within-day residual on identical supported pairs. Compare the two trajectories with each other and with holding the pre-issue reading.

## Measured

Report absolute daily error, RMS at observed instants and the fraction of squared error from each component. Call a mechanism persistent only if it dominates in at least three supported events. Report changes of sign and all gauge losses.

## Results

After the initial update Antioch beat holding in one of four periods. Jersey Point beat it in all four.

At Antioch the daily mean accounts for 84%, 64%, 39% and 70% of squared error in date order. The update reduces daily absolute error from 1517 to 892, 1550 to 671, 792 to 645 and 1103 to 977 µS/cm. By days 11–14 signed errors average +1353, +886, +748 and −1623 µS/cm.

Jersey Point falls from 342 to 92, 455 to 71, 211 to 88 and 300 to 228 µS/cm. Variation within the day dominates three periods here and at Emmaton. At Port Chicago the free run does better than the update in three periods. All original water, prediction and mass checks matched.

## Physics

The mean miss changes sign in the storm. One salt offset would hurt at least one case.

## Prediction

The initial update helps the two San Joaquin sites, with losses elsewhere. See the field report for all five stations.

## Decision

Separate front motion from the local tidal response. Leave the startup rules unchanged.

## Limitations

The first three replays use some later boundary information. The storm has 332 hours and gaps including the end at Port Chicago. All four use historical initial conditions. No matching two-week DSM2 conductivity series was available.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Separate front motion from the local tidal response. Leave the startup rules unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/antioch-branch-errors-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/antioch-branch-errors-20261227.json)
