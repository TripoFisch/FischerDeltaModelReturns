# Did the thermometer method beat its own water trajectory?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pairedair-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The day-change point estimate beat its matching water and holding on all seven launches at the ten thermometers. It still missed other checks.

## Question

When air forcing changes, does the estimate still beat the water simulated with the identical incoming air?

## Method

The original comparisons used a common established water calculation. A postprocessor may appear to win if its revised underlying water already improved. Compare the correct pairing on every clock to isolate the effect.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

With fresh reports the physical estimate reached 0.6844°C at ten sites. Eight of ten and all seven launches beat both the channel driven by the same weather and holding. Under four-hour delays it reached 0.7081°C and won six launches.

At the original six thermometers it was weaker than the previous physical method. The earlier equal regional air forcing won four of seven matched comparisons at ten stations and six at the original six.

## Physics

A shared atmospheric error can make a gauge correction look better against one channel simulation than another. Pairing the same air inputs preserved the apparent launch benefit of the day-change case.

## Prediction

Daily changes, removals and launch uncertainty still limited the day-change option. An improved level does not guarantee improved timing.

## Decision

Do not select the day-change method by region. Compare one common ensemble across all thermometers.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_pairedair.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:24:27.233576+00:00.
- 2026-12-30 · Do not select the day-change method by region. Compare one common ensemble across all thermometers. Recorded at 2026-12-30T18:28:49.817417+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pairedair-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pairedair-20261230.json)
