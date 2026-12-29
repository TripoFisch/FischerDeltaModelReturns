# Does predicting the change in salt fraction improve late forecasts when the initial level is wrong?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-response-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Anchoring modeled changes to the measured day improved many meters and increased average error.

## Question

The timing of an additional intrusion and the stock of salt in the watershed can have different error scales. An absolute forecast uses both as if equally trustworthy.

## Method

Distinguish the background change from the predicted oscillation using symmetric noncausal averaging of the model trajectory alone. Anchor its initial level to the measured 25-hour estimate. Also test bounded multiplicative change and additive change above a recent low. Compare the same procedure with the earlier weekly level instead. No target value may enter the predictor. Preserve sign and no change controls.

## Measured

Use each of the original six dated launches plus September 18, with the first observed result used only after sealing every raw prediction for that launch. Do not let a later initialization train an earlier issue. Require at least 24 valid target readings per scored band and the previous support rule of 126 occupied hours in seven days and a recent reading before any adjustment. Preserve the physical model elsewhere. Measure magnitude, excluded stations, paired hold, deletion of each entire station or start and DSM2 QUAL at five and seven sites on the matching three launches. Keep first five days, week two and day 14 separate. Retain the original seven-window 5 percent station stress gate. Show unmodified control results on identical samples. No direct promotion on known data.

## Results

The additive version gave 436.1 versus 433.9 µS/cm despite 145 of 233 improvements. Using the weekly level gave 446.0 and scaling proportionally gave 464.3.

Applying the change only above a low-water concentration gave 715.1. The plain additive comparison won 15 of 21 wider DSM2 pairs, while 68 full-period cases exceeded the loss threshold.

## Physics

When the predicted fresh and salt contributions are already wrong, a ratio can magnify errors at low concentration.

## Prediction

The additive and multiplicative alternatives are point estimates only.

## Decision

Reject simple concentration rescaling and unrestricted anchoring.

## Limitations

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-response-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-memory-response-20261229.json)
