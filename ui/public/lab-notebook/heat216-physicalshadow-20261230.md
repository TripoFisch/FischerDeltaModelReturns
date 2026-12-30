# Can a standalone solar and tide estimator reproduce the research calculation safely?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-physicalshadow-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The portable estimate reproduced all 1,316 tested trajectories. It explicitly declined unverified arrivals unless retrospective reconstruction was enabled.

## Question

Can a portable function reproduce all supported solar and tidal forecasts without access to a station list, verification records or implicit time corrections?

## Method

A postprocessor should require explicit hydraulic and meteorological units and clocks. It can compare the thermal environment at two limiting sensor exposures without selecting a site-specific rule. Missing support should either decline the estimate or return a labeled fallback.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

Each delivery clock provided 658 trajectories, including all six single-channel omissions. Maximum absolute difference was 2.14 × 10⁻¹³°C or less. Twelve delayed cases with fewer than three donors retained the labeled local fallback.

The verification blocked 2,914 inadmissible cases, including missing solar or heat fields, invalid times, absent receipts in strict mode and observations later than the cutoff.

## Physics

This estimator predicts a sensor response under two exposures to current. It does not adjust any modeled water, calculate a new energy budget or assimilate additional measurements.

## Prediction

Portability tests demonstrate numerical reproduction on existing evidence. Unproved delivery times remain explicitly marked. These controls are distinct from a skill score.

## Decision

Retain the independent NumPy implementation for retrospective research only. Keep live forecasts unchanged.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

A caller must establish a common solver clock, channel orientation, forecast support, weather publication and complete source provenance. The historical test uses unverified-receipt mode.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_physicalshadow.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:17:41.450428+00:00.
- 2026-12-30 · Retain the independent NumPy implementation for retrospective research only. Keep live forecasts unchanged. Recorded at 2026-12-30T18:25:20.673466+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-physicalshadow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-physicalshadow-20261230.json)
