# What freshwater actually entered the tide model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-river-inflow-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The November 19 as-of model fed the Delta far too much Sacramento River water during week two. The archived source records for this check existed only on that final start.

## Question

Do the archived external flows agree with their own source gauges at the same times?

## Method

Pair the named Sacramento, San Joaquin, Yolo, Cosumnes and Toe Drain inputs with their gauge readings, plus a separate check of western water levels. Preserve the documented 25-hour averaging at Freeport.

## Measured

Count time matches, compare mean and error, and separate the first and second weeks. Examine raw and complete 25-hour averages independently.

## Results

The Sacramento input at Freeport averaged 515 m³/s against 376 m³/s measured over 1,328 quarter hours. Mean bias went from −18 m³/s in week one to +300 m³/s in week two.

Comparing the imposed flow with a complete, centered 25-hour mean of measured discharge left 1,229 pairs. The average bias was still +141 m³/s and RMSE was 216 m³/s. Smoothing both records left RMSE of 215 m³/s.

Whole-window mean input errors were +7.3 m³/s at Vernalis, +4.7 on the Cosumnes, +4.6 on the Toe Drain and −0.1 on the Yolo Bypass. All 986 archived Martinez water levels matched the later JSON export exactly.

There were no corresponding source flow observations in the earlier five database windows. Those inputs remain unverified here.

## Physics

This discrepancy is large even after removing most of the tidal oscillation from the Freeport measurements. The extra week-two freshwater can influence salt supply. This test cannot identify its source or prove a salt response.

## Prediction

The final as-of case is a forcing diagnostic, with verification data collected after issue. It gives no evidence that an alternate issue-time input would have improved the forecast.

## Decision

Prioritize a separate issue-time Sacramento inflow experiment. Never feed the measured future discharge into a forecast. Retain the original six-window marsh controls and clocks.

## Limitations

A flow applied to a model can already use a gauge. This checks timing and magnitude of the inputs. Earlier windows can have no source observations available.

## Reproduction

Use fetch_path.py and prepare the verified stage sources first. With both packages mounted read-only run python -Bu river_inflow.py.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked all six windows, retained the five unsupported periods, and handed the week-two Freeport discrepancy to the independent inflow study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-river-inflow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-river-inflow-20261229.json)
