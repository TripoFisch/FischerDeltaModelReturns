# Why do the ten newer thermometers lose on certain launches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-weaklaunch-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Two losses among the newer gauges cannot be removed by correcting the hourly cycle alone.

## Question

Are misses isolated to one bank or a few hours, or are they longer departures affecting many gauges at once?

## Method

Partition the errors of the existing rolling estimate on all eligible starts without changing inputs. Short fluctuations at tidal reversal or in direct daylight have a different remedy from a multi-day temperature bias. Sunlight comes from archived modeled irradiance. Flow orientation follows the registered upstream to downstream reaches, using linear interpolation of the two end fluxes at the mapped station. Positive flow does not necessarily carry salt or imply a geographic ebb.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

On 3 September, all five reporting gauges were predicted too cold on average. Correcting every within-day fluctuation perfectly would leave 0.903°C error, above holding at 0.831°C. On 3 October, four of five were too warm. The equivalent lower bound is 1.265°C, above the channel at 1.184°C.

The 18 September estimate was 0.580°C against 0.569°C for holding. A perfect cycle would reduce it to 0.536°C. The rolling estimate scored 0.720°C in modeled sunlight and 0.724°C in darkness, and 0.708°C and 0.776°C for positive and negative modeled flows.

## Physics

The between-day contribution alone accounted for 61.5% and 81.6% of the site-mean squared error fractions on the September and October 3 launches. Different signed biases across launches point toward changing atmospheric or river forcing rather than a constant offset.

## Prediction

These idealized within-day bounds use later error only to diagnose misses. They cannot be produced in advance.

## Decision

Keep the short-period test, but prioritize the slower weather and water response as a separate question.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_weaklaunch.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:55:17.881621+00:00.
- 2026-12-30 · Keep the short-period test, but prioritize the slower weather and water response as a separate question. Recorded at 2026-12-30T17:59:40.392611+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-weaklaunch-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-weaklaunch-20261230.json)
