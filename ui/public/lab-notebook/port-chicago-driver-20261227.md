# Which part of the tide accounts for the western Delta salt error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/port-chicago-driver-20261227.html) · Delta salinity · 2026-12-27 · completed

A persistent fresh bias accounted for 63–83% of Port Chicago squared error on the first three replays. Best tidal alignment stayed within 15 minutes of the model clock.

## Question

Is the persistent Port Chicago discrepancy mostly a wrong daily mean, an incorrect tidal swing or a seaward conductivity input error?

## Method

Use all four historical windows from bay_seasons_20261227 on identical original initialized model water, before any reporting adjustment. Check raw paired records after origin through each horizon at PCT, MRZ, MAL and Collinsville when supported. Compare prescribed sea input only to the corresponding gauge and only after confirming identity. Compare each held mean, tide and measurement hold.

## Measured

Decompose squared errors into mean bias, daily-mean variation and within-day residual on valid pairs. Report daily and subdaily errors, amplitude, timing within ±6 h, residual by lead, local gradient, direct boundary mismatch and opportunity for matched competitors. Preserve incomplete days, common times and counts.

## Results

A persistent fresh bias accounted for 63–83% of Port Chicago squared error on the first three replays. Best tidal alignment stayed within 15 minutes of the model clock.

In the November 19 storm, the mean offset accounted for only 6%. The seaward Martinez input missed 306 readings by 4,166 µS/cm RMS. Within-day deviations accounted for 96% of that squared error.

## Physics

The first three misses are mostly low mean concentration. The storm also exposes variability missing at the model boundary.

## Prediction

An input mismatch alone cannot show what reaches a gauge farther inland.

## Decision

Test the propagation of a pre-issue tidal boundary at Martinez without shifting the measured clock.

## Limitations

The first three snapshots had no matched MRZ conductivity series. The historical inputs are conditional. Port Chicago and Collinsville were withheld. Mallard Island informed initialization.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Test the propagation of a pre-issue tidal boundary at Martinez without shifting the measured clock.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/port-chicago-driver-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/port-chicago-driver-20261227.json)
