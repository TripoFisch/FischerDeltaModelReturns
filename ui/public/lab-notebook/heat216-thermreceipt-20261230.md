# Do clocks and instrument uncertainty erase the additional point results?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermreceipt-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The estimated gain survives moderate target-reporting delays on average. The archive cannot establish which measurements actually arrived by issue.

## Question

Were the additional station inputs demonstrably in hand at issue, and are the reported improvements robust to ordinary delays and thermometer offsets?

## Method

A point forecast can depend critically on the first measured value while the modeled water evolves independently. The archives can distinguish observation times from recorded retrieval times. Alternative gauge offsets and reporting lags are sensitivities, not estimates of instrument quality.

## Measured

The ten additional mapped CDEC temperature stations on 40 qualifying station-start pairs with 18,031 measurements. The six earlier stations have 39 pairs with 50,345 measurements. Use seven equal-weight starts and score each site first.

## Results

Registered before comparing these estimates.

Of 1,318 additional-site and 3,724 earlier-site accepted observations in the 24-hour initialization windows, none were registered as retrieved by issue. All retrieval timestamps were populated. Later collection does not establish the agency's time of publication.

All 40 additional station-start pairs remain testable after target-only delays. Mean temperature errors were 0.78876°C as recorded, 0.78371°C at one hour and 0.80221°C at four. Matching holding scored 0.98318, 1.00221 and 1.07757°C respectively.

First-hour point error increased from 0.05908 to 0.08785°C and then 0.27286°C as the simulated delay grew. Holding wins at zero added delay. The original second-week advantage fails the requirement to survive every start omission.

Giving each station-start its less favorable sign of a simultaneous 0.1°C offset still leaves the mean projection ahead of water and holding. With one start removed it can fall behind holding by 0.00656°C overall or 0.06880°C during the second week.

## Physics

Offsetting the local measurement changes both the initialization and the measured target. It leaves the independent peer forecasts untouched. This is a paired sensitivity to persistent local bias, not a calibration certificate.

## Prediction

The target history, site selection and donor publication history do not establish a real-time forecast. Neither clock nor sign sensitivity supports an unqualified gain.

## Decision

Require independent, time-stamped operational inputs and wider validation. Preserve the measured timing and sensitivity losses.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

A delay at the additional target alone does not test upstream gauge delay, telemetry failures, model receipt of the weather forecast or sensor fouling. The chosen offset is an uncertainty scenario.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_thermreceipt.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:54:00.208611+00:00.
- 2026-12-30 · Require independent, time-stamped operational inputs and wider validation. Preserve the measured timing and sensitivity losses. Recorded at 2026-12-30T16:56:34.372342+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermreceipt-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-thermreceipt-20261230.json)
