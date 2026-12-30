# Does the older-year heat-memory improvement survive in the moving Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pulsepath-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Weighting incoming temperature changes when they arrived gave small, unreliable gains on the moving water simulations.

## Question

When moving a shared temperature change through a flowing channel, should each increment keep the forecast confidence it had on arrival?

## Method

The 2024 statistical forecast improved when the lead-time weighting for incoming air was separated from the clock for heat transported forward. In a flowing channel, a persistent forecast increment also has two effects in the current point formula. Its temperature change retains heat according to depth-dependent exchange. The outer correction shrinks the whole accumulated signal toward channel temperature. Applying that outer weight at entry may avoid repeated discounting. This changes gauge guidance only.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

At the earlier six thermometers, forecast error declined from 0.5310°C to 0.5295°C, and at the ten added sites from 0.7227°C to 0.7219°C. The joint comparisons against holding and water stayed at six and four of seven launches.

Bacon Island worsened from 0.503°C to 0.513°C. Unweighted increments worsened both groups and doubling physical decay gave mixed results. The small gains reversed when omitting part of the evidence.

## Physics

The heat confidence clock can be separated from thermal memory. The result from the older air-only forecast did not establish that the same operation helps increments from a hydrodynamic model.

## Prediction

Both primary estimates have uncertainty extending to a loss. The ten added gauges still fail the launch requirement.

## Decision

Reject the transferred weighting. Carry forward the original rolling comparison.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_pulsepath.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:50:11.846774+00:00.
- 2026-12-30 · Corrected a wording error before evaluation. The study concerns the forecast lead time of incoming heat. Equations and criteria unchanged. 2026-12-30T17:50:24.954196+00:00
- 2026-12-30 · Reject the transferred weighting. Carry forward the original rolling comparison. Recorded at 2026-12-30T17:59:33.607662+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pulsepath-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pulsepath-20261230.json)
