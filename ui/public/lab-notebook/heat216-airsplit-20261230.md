# Do two competing air forecasts diversify thermal error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-airsplit-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Averaging the two physical forecasts improved both groups, but daily temperature changes were less convincing at ten gauges.

## Question

Can a temperature forecast account for uncertainty in the regional air level without choosing a different forcing for each launch?

## Method

The regional forecast carries a modeled regional air mass. Changes around a local repeating air cycle limit cumulative drift but can miss a real multiday transition. Independent thermal replays of both air trajectories offer a small physically differentiated ensemble. Combining their predictions does not merge water or heat budgets.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

With fresh thermometer reports, the two-member mean reached 0.5066°C at the earlier six and 0.6740°C at ten more. It beat matched channel water and holding jointly at seven and six launches, and at five of six and ten of ten gauges.

Four hours of delayed reports raised the errors to 0.5303°C and 0.6986°C. Adding a third forecast gave 0.509°C and 0.680°C on fresh inputs. The wind-weighted combination was weaker than the equal pair.

## Physics

The regional mean and the day-change estimate encode different assumptions about persistent air temperature errors. Their average concerns the predicted reading. The two simulations conserve heat separately.

## Prediction

A smaller average error did not survive every launch-reweighting and daily-change check. The same dates were already used to discover these methods.

## Decision

Retain the pair for independent implementation and sensitivity tests. Do not publish an improvement from the development starts.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_airsplit.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:24:30.992107+00:00.
- 2026-12-30 · Retain the pair for independent implementation and sensitivity tests. Do not publish an improvement from the development starts. Recorded at 2026-12-30T18:29:56.205386+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-airsplit-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-airsplit-20261230.json)
