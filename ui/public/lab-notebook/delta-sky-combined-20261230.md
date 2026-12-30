# Can measured starting water, stored heat and real weather forecasts work together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-combined-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

With archived weather, adding bed heat storage and a limited update from thermometers lowered water temperature error on every start, yet still lost all six against the fallback used when weather is missing.

## Question

Does a temperature update survive tidal flushing after we supply a weather forecast and account for heat in the bed?

## Method

Repeat the weather trials with all five thermal layers and a network restart using measurements up to the issue time only.

## Measured

Check water and bed heat, the size of the initialization step, thermometer errors and supported forecast hours.

## Results

Across 43,000 readings at six starts, equal-station then equal-start root mean square error fell from 1.595°C with forecast weather alone to 1.501°C with sediment heat storage, then 1.440°C with the volume-limited adjustment (E). The missing-weather control was better at 1.051°C.

E improved day one from 0.920 to 0.540°C, but days eight to fourteen were still at 1.627°C compared with 1.112°C without forecast weather. In the two exploratory branches, removing volume restraint scored 1.294°C overall and blending the two flux laws with E scored 1.117°C.

The blend was better than the fallback at three western stations but worse at the other three. Old River Highway 4 rose from 1.441 to 1.849°C. On 42,391 paired observations with an earlier reading, the blend scored 1.096°C, E 1.414°C and holding the thermometer 0.917°C.

All bed-aware warmups were identical up to the adjustment. The largest relative combined energy residual was below 3.7 parts per billion. Each branch records the initialization energy separately.

## Physics

Keeping bed and water energy accounts separate permits a measured adjustment without confusing it with air or bed heat. Good initial temperatures did not prevent later cooling.

## Prediction

The limited adjustment cleared every test against using forecast weather alone and failed against the missing-weather fallback. The benefit near issue does not establish an improvement in week two.

## Decision

Keep the bed and thermometer changes in research. Do not deploy this combination. Investigate continued heat loss in the eastern channels.

## Limitations

Historical development dates with retrospective hydrology and late thermometer retrievals. No claim of issued skill. Coverage was 332 to 334 hours.

A temperature correction uses local historical readings where available. Performance away from those gauges is an independent question.

## Reproduction

Run delta-sky-heat first. Add the bed column module to the same import path. Run joint.py with each start key, hydraulic cases, driver.json, frozen database and a new output folder.

Run joint.py verify with the new output, original weather controls and the frozen database. Each run must have the same clock, source cycle and sites as its control.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the bed and thermometer changes in research. Do not deploy this combination. Investigate continued heat loss in the eastern channels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-combined-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-combined-20261230.json)
