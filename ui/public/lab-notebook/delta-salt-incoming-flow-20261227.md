# Can a better estimate of river discharge reduce salt errors at withheld gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-incoming-flow-20261227.html) · Delta salinity · 2026-12-27 · completed

Carrying forward the final Verona and Fair Oaks change lowered withheld mean absolute error from 747.5 to 646.8 µS/cm and RMS from 1,064.9 to 831.1.

## Question

Does changing the upstream Sacramento water after issue improve salt predictions at places left out of the starting analysis?

## Method

Run full Sturgeon water and conservative paired conductivity transport for the three incoming alternatives. Use the original eight-gauge initialization at the original analysis time. Compare all reporting withheld stations against observations and holding steady. Check the free branch separately.

## Measured

Require a reduction of aggregate mean absolute and RMS error against the original initialized solution and no loss over five percent in mean absolute error at a station or lead group with at least four station-days. Require at least three reporting sites to improve, and report any losses to holding.

## Results

Carrying forward the final Verona and Fair Oaks change lowered withheld mean absolute error from 747.5 to 646.8 µS/cm and RMS from 1,064.9 to 831.1.

All five reporting stations improved. Holding gave 792.8 and 1,062.2. Mean absolute error worsened by 54.5% on days 3–5 and 32.6% on days 6–10. The final partial day improved from 1,496.7 to 584.3.

## Physics

The freshwater timing affects downstream salinity for many days.

## Prediction

All alternatives failed the middle lead groups.

## Decision

Reject a default change and study the timing of freshwater arrival.

## Limitations

One storm with revised historical measurements and incomplete station coverage. Day 14 has 20 hours. Changed river forcing cannot demonstrate a competitive win against DSM2.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject a default change and study the timing of freshwater arrival.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-incoming-flow-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-incoming-flow-20261227.json)
