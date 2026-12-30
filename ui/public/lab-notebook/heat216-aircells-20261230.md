# Can a representative sample of regional air forecasts improve on one central grid point?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-aircells-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Averaging three distinct forecast cells improved regional air accuracy on six of seven launches.

## Question

Does treating a western marine incursion and the inland forecast as two separate sources make the common air forecast more accurate?

## Method

The earlier spatial experiments retained the central air curve and assigned station differences. A common regional error cannot be resolved that way. The earlier temperature fields and pre-issue local air history permit a distinct regional mean with no post-issue adjustment. Use one value for the shared western forecast cell, not two votes.

## Measured

Compare Sacramento, Stockton, Travis and Rush Ranch station temperatures at the original forecast times and two time tolerances. Keep the 332 or 334 hour common horizon of the water simulations.

## Results

Registered before comparing these estimates.

Equal-station air root mean square error fell from 4.221°C to 4.114°C, and error in daily regional air means fell from 3.506°C to 3.420°C. Six launches improved. This held under the tighter measurement window.

The western wind-weighted estimate won only three launches. The day-to-day change alternative cut daily mean error to 2.995°C but won just two launches at the original matching width.

## Physics

A central grid location can miss the mix of marine and inland air. A common regional forecast represents a different hypothesis from redistributing air differences while retaining that same central mean.

## Prediction

Measured air improved. This alone does not establish improved water temperatures.

## Decision

Take all three archived alternatives into direct heat-budget tests. Keep the equal forecast as the primary regional candidate.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Travis and Rush Ranch share one forecast cell. Measurements remain separate. Historical archive clocks do not establish actual receipt of all extractions before issue.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_aircells.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:16:07.671692+00:00.
- 2026-12-30 · Take all three archived alternatives into direct heat-budget tests. Keep the equal forecast as the primary regional candidate. Recorded at 2026-12-30T18:23:18.150840+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-aircells-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-aircells-20261230.json)
