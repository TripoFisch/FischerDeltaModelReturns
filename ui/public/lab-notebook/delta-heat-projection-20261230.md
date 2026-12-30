# What if the weather changes after the temperature forecast begins?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-projection-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Forecast weather and an estimate of recent heat transport narrowed average error to 0.547°C, down from 0.558°C. The September Rio Vista estimate improved, but holding the last reading still won the three earliest starts.

## Question

Can the archived weather forecast identify a turn in heating or cooling better than the prior week alone?

## Method

Use the first seven days of archived forecast weather to calculate heat input at the previous 25-hour mean measured water temperature. Use only observed history through issue. The forecast cycle began six or eight hours earlier.

Estimate the remaining recent heat budget from observed temperature change, heat exchange and the model channel volume divided by surface area. Keep this extra contribution for the first week. Compare using forecast weather alone and requiring cooling in both the past and projected weeks. Each method weights the same earlier point forecasts.

## Measured

Compare 50,345 common observations at six thermometers over seven starts. Give sites equal weight within each date and give each date equal weight. All values are root mean square errors in °C unless specified.

## Results

Estimated water depths were 3.73 to 12.55 metres. The previous surface heat calculation indicated heating in five of 39 station and start combinations. The forecast calculation including the local remainder indicated heating in 16.

The estimate including recent heat transport scored 0.547°C. Surface heating alone scored 0.553°C and requiring agreement with the past week scored 0.551°C. The pre-issue method scored 0.558°C, the earlier disagreement forecast 0.580°C and holding 0.847°C.

At Rio Vista on September 18, estimated surface cooling before issue was about 46 W/m². The rest of the local budget supplied an estimated 40 W/m². Forecast weather indicated a shift toward heating. Error fell from 0.538°C with the past week alone to 0.357°C. The original fallback simulation still had a smaller error of 0.221°C.

All six station means improved against holding and the corrected weather simulation. The projected remainder gave 0.219°C on day one and 0.648°C in the available second week. It won four of seven dates against each of holding, the earlier disagreement forecast and the prior cooling estimate. Against the disagreement forecast its advantage reversed by 0.0014°C after dropping one start.

## Physics

A projected change of surface heating gave a better estimate of the September transition than extending recent cooling. Holding temperature fixed in this diagnostic can exaggerate a later change in heat flux.

## Prediction

The best mean in this group still failed the minimum date wins. The original Rio Vista fallback remained more accurate in the September event.

## Decision

Keep the local heat balance estimate as a comparison. Test whether allowing water temperature to respond changes the decision.

## Limitations

The unmeasured part of the heat balance includes advection, storage, bed heat, errors in surface forcing and differences between sensors and channel averages. It cannot identify an actual heat source by itself.

This uses measurements recorded by issue and retrieved later on the same seven development starts. These estimates change the output at a thermometer only. They do not change transported heat.

## Reproduction

Run verify_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered fixed-column, surface-only and two-period agreement methods and timing checks before calculating their results.
- 2026-12-30 · Scored all three projections. Recorded the improvement in the September case and the unsuccessful date checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-projection-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-projection-20261230.json)
