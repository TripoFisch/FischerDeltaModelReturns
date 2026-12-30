# How much of an upstream temperature departure should survive the trip?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermdecay-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Local water depth and atmospheric exchange help the extra thermometers. Average point error falls from 0.97931 to 0.78876°C, with only three starts beating both baselines.

## Question

Can the actual modeled depth and atmospheric sensitivity bound how long to preserve the thermometer-based point adjustment?

## Method

The slower routine-site signal lowered the average temperature error but failed some start and daily-change checks. Air-water exchange damps a temperature perturbation even with no flow. For a local water column of depth h a perturbation loses a fraction of its remaining strength per unit time equal to the negative derivative of net heat flux with temperature divided by the water heat capacity and h.

## Measured

The ten additional mapped CDEC temperature stations on 40 qualifying station-start pairs with 18,031 measurements. The six earlier stations have 39 pairs with 50,345 measurements. Use seven equal-weight starts and score each site first.

## Results

Registered before comparing these estimates.

The earlier routine-site transfer scored 0.80720°C. Letting the local surface heat budget damp the full temperature adjustment produced 0.78876°C, better than the 0.97931°C raw model and 0.98318°C holding. Seven of ten sites and three of seven starts beat both.

For days eight onward the damped point error was 0.93581°C versus 0.97262°C with undamped transfer, 1.01275°C in the simulated channels and 1.12972°C for holding. On daily changes damping worsened the transfer score from 0.35431 to 0.35979°C.

By day seven the estimated surviving anomaly ranged from 6.9% to 82.9% across the screened site and launch combinations. Damping only the starting discrepancy scored 0.94773°C and damping only the difference in changes scored 0.84755°C.

At the six earlier instruments the damped result was 0.58219°C, behind 0.54180°C from the existing local method. First-hour holding at the additional instruments was also better at 0.05201 versus 0.05908°C.

## Physics

The temperature derivative of net atmospheric heating determines local thermal memory for a modeled water depth. It does not describe tributary routing or mixing in a moving water parcel.

## Prediction

Meaningful average gains at new sites fail repeated-date and daily-change tests. The earlier station-specific point forecasts remain stronger.

## Decision

Retain atmospheric damping as an experimental additional-site projection. Test updated pulse timing, receipt delays and measurement sensitivity before considering any deployment.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

These are forecasts at measurement points. No temperatures in the underlying simulation change. Sites on one river and dates within a season are not independent. The retrospective archive cannot certify timely receipt.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_thermdecay.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:50:49.526298+00:00.
- 2026-12-30 · Retain atmospheric damping as an experimental additional-site projection. Test updated pulse timing, receipt delays and measurement sensitivity before considering any deployment. Recorded at 2026-12-30T16:56:25.329149+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermdecay-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-thermdecay-20261230.json)
