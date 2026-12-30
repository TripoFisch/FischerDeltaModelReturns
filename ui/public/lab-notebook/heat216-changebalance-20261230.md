# Can one forecast guide average temperature and another guide daily changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changebalance-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The constrained reconstruction made small improvements in average levels and daily changes. Its apparent gain did not persist when a launch was omitted.

## Question

Does requiring consistent levels and successive changes along each forecast clock improve both targets?

## Method

A forecast can move in the right direction but start at the wrong temperature, or predict the right mean while daily movements are wrong. The paired forecast carried the better average temperature and showed weaker daily changes at some gauges. Both estimates exist at issue. A constrained reconstruction can reconcile a thermometer trajectory without moving a water parcel or changing any forecast time.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

Fitting the paired forecast in level and the original in daily changes gave fresh level errors of 0.50625 and 0.67383°C. The unchanged pair had 0.50656 and 0.67401°C. Changes reached 0.24616 and 0.35154°C.

Balancing changes every quarter hour gave 0.50597 and 0.67367°C. Borrowing daily changes from the median across weather cases reached 0.50567 and 0.67349°C. Its change error at the ten was 0.35254°C, worse than the original physical estimate.

## Physics

The tridiagonal solution reconciled two issued time series at fixed measurement times. It preserved the initial value and solved the constrained equations without prescribing a thermal source.

## Prediction

The improvements were tiny. They did not survive every leave-one-out or whole-launch uncertainty check. A balanced curve cannot be used to infer an improved energy balance in the channel.

## Decision

Reject the curve reconstruction and pursue improvements in the weather-driven physical replay.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changebalance.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:51:50.843971+00:00.
- 2026-12-30 · Reject the curve reconstruction and pursue improvements in the weather-driven physical replay. Recorded at 2026-12-30T18:55:31.894825+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changebalance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changebalance-20261230.json)
