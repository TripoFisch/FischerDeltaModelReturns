# Can the water at launch provide a thermal reference without another weather file?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatmemory-anomaly-20261229.html) · South Bay water temperature and missing heat · 2026-12-29 · completed

A launch-temperature anchor reduced the all-date average but missed more than half a degree on several comparisons.

## Question

Does anchoring thermal equilibrium to the gauge reduce the summer drift of the earlier heat budget?

## Method

Keep the two-metre water layer, hourly atmospheric and replacement rate constants, quarter-hour heat integration, 168-hour reservoir memory and daily weather inputs. Change only the constant offset in the forecast equilibrium. Set the first forecast day’s equilibrium to the launch estimate, keeping subsequent swings in daily air and solar input. An alternative anchors to the mean of the first three forecast days, reducing sensitivity to one weather day. Another fixes the mean equilibrium over all forecast days at the prelaunch background. All three integrate physical heat and external water exchange separately. Test ordinary and Gate replacement. Include a first-day variant with the incoming source frozen at the initial value.

Freeze all formulas before calculation. Use the 14 days after the 15th and the 29th of November 2016, March 2017 and July 2016 and 2017, UTC. Use every earlier eligible observation from the two Alviso and two pier gauges. The known day-one, fortnight, hold, local relaxation, slow and Gate cases remain separate controls. Require lower pooled RMSE than all three of slow exchange, day-one and fortnight references in each slough and pier family, both seasons and second weeks, with no individual loss over 0.1°C against the day-one control and no additional hot or cold exposure error. Keep results against holding the latest value visible. Include late ties, alternate sensor times, freshness, native cadence, weather sampling, station flags and day exclusions. Count supported cases and raw readings. Preserve solar amplitude, four harmonic frequencies and calendar choices from the previous experiment.

## Measured

Require heat conservation, exact identity of the earlier controllers and no numerical change after hiding all future temperatures. Retain results on both warm and shoulder seasons and every individual launch.

## Results

On 39,964 readings in 30 historical launches the local equilibrium anchor reduced 14-day temperature RMSE from 1.382 to 1.325°C. It won 16 launches. Holding the latest water reading gave 1.792°C.

The Alameda launch on 15 March 2017 lost 0.823°C against the earlier day-one air response, or 1.136°C in week two. Including the tidal route gave 1.334°C overall. Holding incoming temperature at the initial value gave 1.322°C.

Gate exchange without any new anchor retained 1.126°C in this sample. No new method passed the seasonal or worst-case guard.

## Physics

Fixing equilibrium from one day suppresses some summer bias but can remove a valid seasonal change.

## Prediction

The apparent overall gain reverses under a date omission and one weather or timing stress.

## Decision

Reject the launch anchor as a general replacement. Compare longer prelaunch histories on paired dates only.

## Limitations

The air input is a reforecast and 24 hours of approximate equilibrium is an assumption. This is a hindcast comparison on previously inspected windows.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run compare.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the launch anchor as a general replacement. Compare longer prelaunch histories on paired dates only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatmemory-anomaly-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatmemory-anomaly-20261229.json)
