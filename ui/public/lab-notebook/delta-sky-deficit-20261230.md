# Separating the effects of dry air and wind on Delta water

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-deficit-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Restoring the earlier dew point cut average forecast-driven error from 1.27 to 1.11°C. Restoring wind alone made it worse. The new humidity and wind-energy calculation reduced the cold bias but increased error overall.

## Question

Which input contributes to the cold water bias, and do forecast changes travel better than absolute values?

## Method

Reuse six weather cycles with one-at-a-time substitutions and a forecast of local humidity deficit and wind energy.

## Measured

Matched water temperature error, signed changes, forecast lead, consistency and energy checks.

## Results

For 43,000 matched temperatures, the mixed heat law with weather forecasts scored 1.266°C. Replacing only dew point with the earlier local mean scored 1.113°C, wind alone 1.443°C and both 1.269°C. The control without weather forecasts scored 1.051°C.

Average signed error changed by +0.368°C when restoring dew point and −0.106°C when restoring wind. The two changes together differed from their sum by +0.002°C. At Old River Highway 4, replacing dew point cut error from 1.993 to 1.507°C. At Mallard Island it rose from 0.885 to 0.972°C.

The experimental local deficit and wind-energy calculation reduced average bias from −1.033 to −0.541°C. It improved four starts against the weather model but lost all six against the fallback. Overall error reached 1.392°C, and week two rose to 1.605°C. On the 42,391 persistence matches the new calculation scored 1.377°C versus 0.917°C for holding.

Each fixed dew point alternative required 460 saturation limits. The deficit calculation hit the dry bound 670 times and the saturated bound 941 times over 8,024 supported weather steps. The control hashes and all warmups matched. Relative heat residuals remained below 3.7 parts per billion.

## Physics

The response to humidity was larger than the response to wind in these development replays. Better mean temperature does not rule out damaging changes in timing or amplitude.

## Prediction

Neither substitution nor transferring changes in humidity deficit and wind energy cleared the full set of water temperature checks.

## Decision

Reject the wind-energy and deficit transfer. Keep forecast wind in the next experimental comparison and isolate humidity and cloud cycles.

## Limitations

No post-issue weather observations were supplied to the integration. Historical water flows and earlier measured inputs are retrospective. Results cannot be used as issued-forecast scores.

The preceding day may have unusual wind. The floor uses the driest input dew point, and the number of imposed bounds limits the physical interpretation of the new method.

## Reproduction

Run the weather controls first, then deficit.py for all six starts and its verify command. Run audit.py with the four sets of paired results and heat attribution.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject the wind-energy and deficit transfer. Keep forecast wind in the next experimental comparison and isolate humidity and cloud cycles.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-deficit-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-deficit-20261230.json)
