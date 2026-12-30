# Can forecasts at regularly monitored sites supply the slower temperature change elsewhere?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-harbortrend-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Transferring the slower change from forecasts at six regularly monitored channels cuts additional-site point error by 17.6% compared with the simulated channels.

## Question

Can the previously tested point forecasts at the six regularly monitored channels make useful predictions at the additional ten sensors without another run of the water model?

## Method

In the earlier shared-change test the additional thermometers favored the slow change calculated across modeled reaches. The original channel set already has forecasts that incorporate local solar exposure and water residence. Test whether those physically adjusted departures are transferable, including to channels without a verified registration as a routine temperature station.

## Measured

The ten additional mapped CDEC temperature stations on 40 qualifying station-start pairs with 18,031 measurements. The six earlier stations have 39 pairs with 50,345 measurements. Use seven equal-weight starts and score each site first.

## Results

Registered before comparing these estimates.

The ten new sites gave 0.80720°C versus 0.97931°C for raw simulated water, 0.98318°C for holding and 0.86202°C for transfer from unadjusted model channels. Six sites and four starts beat both original baselines.

The second-week result fell from 1.01275 to 0.97262°C and beat holding at 1.12972°C. Error in 24-hour changes was 0.35431°C, slightly worse than 0.35422°C when sharing the raw slow changes. That tiny numerical difference does not establish a physical loss.

Sharing half the point change scored 0.84026°C, and using the whole median trajectory scored 0.81134°C. At the earlier sites, transferring other stations' slow changes scored 0.58528°C versus 0.54180°C with the original local method.

## Physics

The external signal comes from the prior physically informed point estimates. Target sites keep their own short-period changes. A sensor's channel is removed from its own reference median.

## Prediction

Four improving dates and the earlier-site result leave the predeclared criteria unmet.

## Decision

Keep the transferred signal for thermal-memory tests at added locations. Preserve the earlier point controls and all raw channel scores.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

These are forecasts at measurement points. No temperatures in the underlying simulation change. Sites on one river and dates within a season are not independent. The retrospective archive cannot certify timely receipt.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_harbortrend.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:48:50.462149+00:00.
- 2026-12-30 · Keep the transferred signal for thermal-memory tests at added locations. Preserve the earlier point controls and all raw channel scores. Recorded at 2026-12-30T16:56:20.706432+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-harbortrend-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-harbortrend-20261230.json)
