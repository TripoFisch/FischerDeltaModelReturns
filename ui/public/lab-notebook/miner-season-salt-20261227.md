# Does changed bend resistance preserve the salt forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/miner-season-salt-20261227.html) · Delta salinity · 2026-12-27 · completed

Across 336 station-days bend resistance changed conductivity MAE from 536.72 to 536.63 and 536.67 µS/cm. Holding steady scored 533.54.

## Question

How does the Miner water change affect the eight withheld gauges and the long end of the conductivity replay?

## Method

Run both sensitivities with the original transport, free simulation and issue initialization. Reuse exact controls and holding steady at all eight gauges. Compare measured daily means with equal station-day weight, overall and by gauge and lead, including day 14 separately. Use original units µS/cm. Require exact warm-up period, pre-analysis equality between free and analysis within each simulation, issue cutoff, site coverage and original source hashes. The starting water and prior transport can respond to the revised resistance.

## Measured

Require a lower overall initialized mean absolute error for both spacings and no site, event or supported lead group above a five percent loss for either configuration. Also report free-branch changes. Require both unaccounted inventory fractions below one part per million. No fresh DSM2 salt contest unless a matched conductivity archive exists.

## Results

Across 336 station-days bend resistance changed conductivity MAE from 536.72 to 536.63 and 536.67 µS/cm. Holding steady scored 533.54.

October and day 14 became slightly worse. All six altered salt simulations closed within 0.51 parts per million. No salt group breached the five percent loss limit.

## Physics

Both water changes have very small downstream salt effects here.

## Prediction

The salt screen passed narrowly but the discharge experiments failed.

## Decision

Leave the resistance unchanged. Do not claim an operational salt improvement.

## Limitations

Three conditional historical events, uneven gauge coverage and no verified real-time receipt sequence. The regional boundaries mix historical observations and other inputs.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Leave the resistance unchanged. Do not claim an operational salt improvement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/miner-season-salt-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/miner-season-salt-20261227.json)
