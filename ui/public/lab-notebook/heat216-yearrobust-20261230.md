# How sensitive is the 2024 heat impulse result to the choice of dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearrobust-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The 2024 improvement depended on the weather period and failed the stricter monthly check.

## Question

Does retaining weather confidence at delivery still help in warm and cold launches, all calendar months, every phase of spaced, non-overlapping launch windows and on an hourly clock?

## Method

Consecutive fortnight forecasts repeatedly encounter the same weather and temperatures. An apparent benefit can be concentrated in one cooling event. Keep the same pre-2023 gain and relaxation time. Use the air perturbation already available at launch, relative to the same issue climate curve, to label warming and cooling without using verification temperatures.

## Measured

Compare 533,569 historical hourly readings on 22,471 site-days across 142 July to November 2024 launches at six interior gauges and six river or boundary gauges. Daily errors refer to means over identical observed hours.

## Results

Registered before comparing these estimates.

All fourteen start offsets improved at the interior stations, but only twelve improved at the rivers. The correction helped in both warming and cooling subsets.

Interior July error rose by 0.022°C and river October error rose by 0.015°C. The largest single-launch increases were 0.098°C and 0.104°C. Both five-month resampling ranges include losses.

## Physics

Neighboring forecasts share many weather and temperature observations. Testing all phases of non-overlapping launch windows limits dependence on one chosen starting day.

## Prediction

A small average gain conceals adverse months. Five launch months leave large uncertainty about transfer to the next season.

## Decision

Reject adoption of the revised clock on present evidence. Keep its paired calculations for method comparison.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Many starts share the same weather, river events and instrument readings. Atmospheric guidance uses three issued air samples per day. The 2024 statistical water model cannot establish skill of the 2026 hydraulic forecast.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_yearrobust.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:53:48.606947+00:00.
- 2026-12-30 · Reject adoption of the revised clock on present evidence. Keep its paired calculations for method comparison. Recorded at 2026-12-30T17:58:25.038684+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearrobust-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-yearrobust-20261230.json)
