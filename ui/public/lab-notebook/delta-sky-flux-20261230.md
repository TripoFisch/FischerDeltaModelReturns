# Which weather errors matter for heat loss from the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-flux-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The dry forecast air produced the largest excess cooling in the heat calculation. Cloud differences also mattered. On average wind differences moved the result in the opposite direction.

## Question

Can one weather variable explain most of the excess surface cooling at measured water temperatures?

## Method

Compare forecast and observed air in the same surface heat calculation and separate contributions by averaging over every substitution order.

## Measured

Signed and absolute model heat flux differences, support and attribution at two weather coverage thresholds.

## Results

321 of 335 eligible times had enough weather and water data. These included 1,768 simultaneous water temperatures. Fourteen times on the November 2 run lacked weather. No dew point exceeded the forecast air temperature at the selected times.

With river heat exchange, forecast weather reduced estimated heating by 33.1 W/m² on average versus measured weather at the same water temperature. Dew point contributed −30.2 W/m², clouds −20.8, air temperature +14.7 and wind +3.2. With mixed exchange the net was −28.3 W/m², including −23.9 from dew point and −20.8 from clouds.

The dew point term was negative on all six starts under both heat laws. Requiring three common weather stations retained 302 times and 1,664 temperatures. Dew point was still the largest cooling term, −29.5 and −23.3 W/m² respectively.

Absolute differences averaged 82.1 W/m² with river exchange, 74.5 with mixed exchange, and 55.5 using the fallback. Its signed mean of +5.2 W/m² conceals large errors that cancel. All four contributions closed to within one millionth of a watt per square metre.

## Physics

A low dew point increases the modeled vapour pressure gradient. Clouds affect both incoming sunlight and longwave radiation. Separate air, humidity and wind errors can offset one another.

## Prediction

The calculations diagnose instantaneous surface flux. No observed flux, measured bed heat, or predictive accuracy was inferred from the differences.

## Decision

Prioritize humidity and cloud inputs before changing the wind law. Retain all proposed changes as experiments until they improve actual water measurements across starts.

## Limitations

The calculated comparison uses station weather as a reference at six-hour intervals. It does not measure net heat transfer directly. The air and water sensors sample different places.

All permutations are used to divide interactions fairly. Some intermediate substitutions combine incompatible air and dew point values. These synthetic combinations never enter the water model.

The pressure in each calculation stays fixed at the corresponding branch value. River inflows, drainage, bed exchange and water movement are outside this test.

## Reproduction

Use the delta-sky-heat controls and add the delta_sky_runs_20261230 folder to the module path. Run flux.py with the six case folder, pinned driver and frozen reference database. The measured weather is read only for this calculation.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Prioritize humidity and cloud inputs before changing the wind law. Retain all proposed changes as experiments until they improve actual water measurements across starts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-flux-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-flux-20261230.json)
