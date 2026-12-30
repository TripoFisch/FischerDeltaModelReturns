# Can the local heating cycle and the regional weather trend be separated in the atmosphere?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changecycle-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Retaining the recent local heating cycle slightly helped regional air. It lost to the existing average of two forecasts.

## Question

Does a local temperature cycle carry through an arriving front better than the forecast cycle?

## Method

Seven days of pre-issue air provide a local daily range. The regional forecast may be better at synoptic changes than at resolving a typical local afternoon or night. The earlier second-week calculation treated central air and wind together, leaving this question open for the three-cell mean.

## Measured

Seven existing runs, with water and weather forecasts overlapping 334 hours on six and 332 on the last. At 30-minute tolerance there are 753 Sacramento, 748 Stockton, 733 Travis and 334 Rush Ranch air temperature matches. At 15 minutes Sacramento has 752. The daily check uses 94 monitored days with at least four time slots and at least two air stations each.

## Results

Registered before comparing these estimates.

With 30-minute tolerance, adding the previous cycle to the regional mean curve missed by 4.094°C, versus 4.114°C for regional air alone and 3.711°C for the paired forecast.

Averaging the two fast cycles gave 4.029°C, and scaling the regional fluctuations to the local daily range gave 4.151°C. The first two won two launches apiece, the scaled case only one.

## Physics

A local solar pattern can account for some repeating timing differences. It cannot tell us if an expected cold spell will arrive.

## Prediction

None of the choices supported using a different daily cycle throughout the forecast. Late errors were above 4.73°C in this comparison.

## Decision

Reject the cycle replacement and leave the archived local weather unmodified.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Travis and Rush Ranch have different observed temperatures and share a model forecast grid cell. These are air temperature errors at reporting sites. Actual late deliveries remain unknown. The same development dates have informed earlier tests.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changecycle.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:41:48.130241+00:00.
- 2026-12-30 · Reject the cycle replacement and leave the archived local weather unmodified. Recorded at 2026-12-30T18:44:13.581611+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changecycle-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changecycle-20261230.json)
