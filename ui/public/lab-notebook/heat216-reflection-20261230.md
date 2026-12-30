# Does the sun angle change how much the Delta warms?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-reflection-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Accounting for the angle of sunlight helped the point estimates but worsened simulated channel averages. The west and inland channels responded differently.

## Question

Does replacing a fixed reflection fraction with incidence-dependent water reflection improve the earlier air-forced forecasts?

## Method

At grazing incidence more incoming sunlight can reflect off a smooth water surface. The effect should vary over a day and across seasons even at fixed cloud cover.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The seven freshly repeated controls matched the earlier paired calculations exactly. With angle-sensitive reflection the channel-mean temperature error rose from 0.81555°C to 0.82416°C. Western error fell 0.00852°C and inland error rose 0.03312°C. Only two station means and two starts improved.

The earlier point estimate improved from 0.54180°C to 0.52930°C against 0.84688°C for holding. It improved four starts. Second-week point error fell from 0.64055°C to 0.62331°C, while second-week channel error rose from 0.83691°C to 0.84598°C. Error in the 24-hour change fell from 0.25123°C to 0.25072°C.

The effective reflected share ranged from 5.39% to 10.01% across starts. The daily-mean control scored 0.82245°C in channels and 0.52968°C at points. Fully direct and fully diffuse limits gave 0.82888°C and 0.81808°C in channels. Neither passed.

## Physics

Most of the apparent point gain remained when reflection was constant within a day. The test cannot attribute that gain to the within-day shift in sunlight.

## Prediction

The opposing regions and the weaker direct solver failed the registered rules. The station change did not reach the five-date threshold.

## Decision

Reject changing regional reflection on these data. Test channel shadows and the timing of energy returned from the bed separately.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The optics approximate calm, clear water. Cloud amount is a proxy for diffuse radiation. Wind roughness, whitecaps and the reflected fraction were not measured.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_optics.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:43:59.033513+00:00.
- 2026-12-30 · Reject changing regional reflection on these data. Test channel shadows and the timing of energy returned from the bed separately. Recorded at 2026-12-30T15:56:01.076886+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-reflection-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-reflection-20261230.json)
