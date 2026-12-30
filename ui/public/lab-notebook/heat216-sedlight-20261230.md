# Can the riverbed store part of the sunshine that would heat the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-sedlight-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Temporarily storing light at the bed changed the station error by about one ten-thousandth of a degree. It did not improve channel temperature or the second week.

## Question

Does delayed return of penetrating sunlight reduce temperature errors without changing channel geometry or the daily energy supplied by the atmosphere?

## Method

In a shallow clear channel, some light may reach the bed. A layer of sediment can warm first and return heat later. This test routes only the penetrating sunlight through an additional energy account. It does not introduce the full conductive bed model tested earlier.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The clear-water scenario routed 2.40–3.06% of absorbed shortwave through the bed. The same calculation with a constant 25 mg/L of suspended material routed 0.21–0.28%. All three energy ledgers closed to less than 2e-15 relative residual.

On the same 50,345 readings, average station RMSE after the clear-water delay was 0.54169°C compared with 0.54180°C before and 0.84688°C holding steady. Direct channel error rose from 0.81555°C to 0.81603°C. The second-week station result also got slightly worse at 0.64061°C versus 0.64055°C.

The turbid case returned 0.81563°C channel error and 0.54186°C station error. Emptying the bed at launch gave 0.81635°C and 0.54148°C. Neither improved the underlying channel prediction.

## Physics

The existing optical relation allows a small fraction of light to penetrate to the bed. Even clear water left little energy for this particular day-to-night exchange across the network. This test does not establish measured transmission or thermal contact.

## Prediction

No version passed the predeclared forecast checks. A 0.00011°C difference does not establish useful predictive gain given uncertain instrument and model support.

## Decision

Reject this one-reservoir optical delay as a forecast change. Keep the closed heat ledger and the clear versus turbid comparison for future studies.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The two sediment concentrations are scenarios, not observations or sediment forecasts. No measured bed temperature or water clarity was available.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_optics.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:54:30.889889+00:00.
- 2026-12-30 · Reject this one-reservoir optical delay as a forecast change. Keep the closed heat ledger and the clear versus turbid comparison for future studies. Recorded at 2026-12-30T16:05:28.773898+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-sedlight-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-sedlight-20261230.json)
