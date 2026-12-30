# Should the persistent air forecast adapt to an approaching front?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeregime-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Updating temperature persistence with later days of the forecast made air error larger. The prior weather week supplied the stronger fixed estimate.

## Question

Can the newly issued trajectory itself reveal when yesterday's weather persistence is becoming unreliable?

## Method

A lag estimated on seven preceding days can represent a rapidly warming or cooling regime that is already ending. A forecast weather model can reveal that shift before any later thermometer is read. It can also create a spurious one.

## Measured

Seven existing runs, with water and weather forecasts overlapping 334 hours on six and 332 on the last. At 30-minute tolerance there are 753 Sacramento, 748 Stockton, 733 Travis and 334 Rush Ranch air temperature matches. At 15 minutes Sacramento has 752. The daily check uses 94 monitored days with at least four time slots and at least two air stations each.

## Results

Registered before comparing these estimates.

At the four weather stations the earlier fixed persistent mean scored 3.621°C over the full period, 4.241°C late and 2.811°C on daily signed errors. Updating the persistence from the issued weather increased these to 3.697, 4.319 and 2.870°C.

Estimating persistence over overlapping 24-hour means gave 3.664°C overall. The hour-specific estimate reached 3.672°C. They beat the two controls on zero and two starts respectively. The earlier fixed method remained ahead at the tighter 15-minute match.

## Physics

The forecast can indicate a changing atmosphere. Re-estimating its own persistence from those same predicted days can also amplify forecast bias.

## Prediction

Neither a moving estimate nor more detail within the previous week earned an improvement against the fixed estimate on these measurements.

## Decision

Keep the frozen memory fraction as the comparator. Do not add these variants to a thermal solve.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Travis and Rush Ranch have different observed temperatures and share a model forecast grid cell. These are air temperature errors at reporting sites. Actual late deliveries remain unknown. The same development dates have informed earlier tests.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeregime.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:57:52.994425+00:00.
- 2026-12-30 · Keep the frozen memory fraction as the comparator. Do not add these variants to a thermal solve. Recorded at 2026-12-30T18:59:44.492545+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeregime-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeregime-20261230.json)
