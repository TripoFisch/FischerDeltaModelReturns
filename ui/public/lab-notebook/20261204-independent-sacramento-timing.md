# Two new winter pulses separate routing improvements from constant bias

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-independent-sacramento-timing.html) · River budgets and transport · 2026-12-04 · completed

Independent January and February pulses provide usable lower-river wave timing. January improves with the shorter routing rule, but February becomes too early. Most apparent winter error reduction comes from removing a constant offset, not adding storage.

## Question

Does the earlier local Verona-to-Freeport improvement survive new events when geometry, delay, storage and constant-offset alternatives are compared explicitly?

## Method

Retrospective notebook write-up of two frozen selection plans, selected before candidate scoring. Calendar windows were selected from upstream waveform and finite support, not target amplitudes or model errors.

The first cohort selected May 15, July 25 and September 15, 2026 as nonpulse controls. Because no closed pulse existed, a separate winter plan was frozen before candidate scores and selected January 4 and February 21 pulses plus a March 1 control.

March overlaps the February window and is not a third independent event. The cohorts are independent of the April/November river development cases, not guaranteed unseen during all historical development.

Compare eight fixed alternatives: persistence; old zero-transit anchored; old central anchored and absolute; new translation anchored and absolute; new storage anchored and absolute.

Use observed upstream boundaries, identical candidate support, native discharge and identical retrospective Godin filtering. Winter geometry fits use only measurements before January 1, 2026. No coefficient is tuned to these outcomes.

## Measured

All 288 score records across six windows, three targets, eight alternatives and two filters: MAE, RMSE, bias, NSE, volume and censored timing.

Observed apparent crest lag and predicted crest/recession error for fully supported local winter pulses.

Eighteen exact storage-chain budgets, source quality and geometry/parameter receipts.

## Results

Local January native RMSE improves from 94.06 m³/s for old zero-transit anchored routing to 69.06 for new absolute storage; February improves from 66.84 to 65.39. But old central absolute routing already gives 71.13 and 65.64, respectively.

The apparent observed Verona-to-Freeport crest lags are 7 hours in January and 8 hours in February. Old-to-new crest errors change from +4 to −1 hour in January, but from −1 to −5 hours in February.

February absolute half-excess recession error worsens from −4.39 hours with old central routing to −8.65 hours with new storage.

Storage alone improves the two pulse native RMSEs by only 0.55 and 0.52 m³/s beyond new translation. A small improvement in these deterministic scores does not establish general superiority.

Seasonal controls often favor retaining the offset. July local filtered storage RMSE is 9.70 m³/s with it and 23.08 without it. The overlapping March control also regresses against old absolute routing.

January through-Freeport retains only 52 filtered hours; September local retains only 103.5 native and 41 filtered hours. These are not complete 14-day validations.

All 288 metrics and 42 raw files passed independent arithmetic/hash checks. Maximum accumulated storage-ledger residual is 1.84e-5 m³. Seven focused tests passed; the score job used 3.021 CPU seconds and about 148 MiB.

## Physics

The measured winter waves narrow the timing question: uniformly shortening the lower-reach delay is not consistently correct. Conservative storage remains numerically sound, while a constant offset can conceal unresolved real water exchanges.

## Prediction

This is useful conditional lower-river evidence, not issued 14-day forecast skill. The two pulses do not justify a universal routing or offset rule, and upper timing remains unvalidated.

## Decision

Retain all eight controls and the physical conservation repair. Do not promote one delay or anchoring choice everywhere. Pursue boundary accounting and independently constrained backwater/storage behavior.

## Limitations

Future upstream flows are observed; downloads can contain revised or provisional measurements.

Godin filtering uses 35 hours of later support. Apparent flood-wave crest separation is not tagged-water or contaminant transit.

Through-Verona dates were selected using Verona as the local experiment's upstream waveform, so they are not independently selected upper timing cases.

Sparse historical geometry, the old Gridley proxy and weak Freeport area-flow relation remain. Numerical ledger closure does not close observed river budgets.

## Reproduction

Use the two immutable source plans, selections and run.py under tools/validation/river_independent; keep all raw source closure and declarations with results.

The completed run and exact source bytes are archived under river-salinity-20261204b on the compute server. The pushed e117e8c commit passed all four CI jobs.

## Record history

- 2026-12-04 · Retrospective notebook write-up preserving the original pre-score selection declarations and every weak or incomplete case.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-independent-sacramento-timing.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-independent-sacramento-timing.json)
