# Could temperature calibration drift outweigh the gains at the ten added sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-physicalbias-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The trial offsets did not explain away the fresh gains. They also left the original six worse with delayed thermometers.

## Question

How stable is the paired change if the thermometer and its earlier history are all shifted by a tenth of a degree?

## Method

Correlated calibration error can move a held value and its verification target together. Comparing against unchanged truth while altering only inputs would overstate the sensitivity of a persistent instrument offset. The measured thermal cycles themselves depend on changes, while weighting and conductor forecasts may respond to the level.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

For the ten added thermometers, every tested sign assignment improved on rolling by 0.0184°C to 0.0197°C with fresh readings and 0.0087°C to 0.0158°C after four-hour delays.

Across the original six, changes ranged from −0.0033°C to −0.0022°C while fresh, then +0.0046°C to +0.0123°C when delayed. Bacon Island improved slightly in all tested scenarios.

## Physics

A constant instrument offset can affect starting conditions and later verification in the same direction. Its effect is different from changing only a forecast input. Temperature changes and a fitted diurnal cycle largely cancel such a shift.

## Prediction

These bounds apply to a hypothetical constant offset at each thermometer. Missing reports, drift, depth, thermal lag and calibration accuracy require independent evidence.

## Decision

Keep both delivery clocks and continue research on the delayed losses. Do not infer precision from the assumed offsets.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

The ±0.1°C offsets are a stress test. They are neither manufacturer tolerances nor a statistical estimate of uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_physicalbias.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:17:35.544897+00:00.
- 2026-12-30 · Keep both delivery clocks and continue research on the delayed losses. Do not infer precision from the assumed offsets. Recorded at 2026-12-30T18:25:27.209400+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-physicalbias-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-physicalbias-20261230.json)
