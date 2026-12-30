# Does an air improvement over six launches transfer to water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-regionalheat-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Using three distinct air forecasts reduced mean water errors by about half a percent. The original six thermometers missed the five-launch requirement.

## Question

If the average of three independent air forecast cells better represents the region, does it also improve water temperatures?

## Method

Air forecast errors strongly co-varied with water errors in the retrospective diagnostic. The equal average across distinct cells met the air-only criteria. Replacing only that forcing is a causal test of whether the change helps modeled water.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

At six earlier gauges the unadjusted simulated temperature improved from 0.8156°C to 0.8117°C on average. Four of seven starts improved. At ten more it improved from 0.9793°C to 0.9744°C on five starts.

Current-driven marine weighting and a changing-air alternative each had weaker launch consistency. Relative budget errors stayed below four parts in a billion.

## Physics

The improvement from a broader air estimate was much smaller in water than in air. Initial conditions and incoming water remain relevant.

## Prediction

This atmospheric change is promising in one group and insufficiently consistent in the other. A trial start failed from colliding study module names. Isolating the import paths allowed all 21 solver cases to complete.

## Decision

Keep the regional mean as a research hypothesis. Do not replace atmospheric inputs from these historical comparisons.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_regionalheat.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:18:21.174534+00:00.
- 2026-12-30 · Keep the regional mean as a research hypothesis. Do not replace atmospheric inputs from these historical comparisons. Recorded at 2026-12-30T18:25:35.736462+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-regionalheat-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-regionalheat-20261230.json)
