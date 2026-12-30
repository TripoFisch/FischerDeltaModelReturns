# Can recent prelaunch oscillations select their own physical description?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-phaseproof-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Short pre-issue checks were weaker than a simple average of the two physical responses on the ten later gauges with fresh inputs.

## Question

Do a thermometer's preceding hours distinguish a tide with strong channel current from one where changing volume and heating are enough?

## Method

The solar and hydraulic response helped some gauges but the longitudinal velocity can become an inexact proxy for which bank reaches the sensor. A prior blind forecast of local oscillations can test whether that response is repeatable without examining post-issue temperatures.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

The historical comparison used an 18-hour interval that was excluded from fitting. The inverse-variance choice reduced the average from 0.5310°C to 0.5261°C at the earlier six and from 0.7227°C to 0.7062°C at the other ten. This still gave four joint wins at ten.

An equal average of two physical forecasts reduced errors to 0.5282°C and 0.7036°C. It beat holding and channel estimates together on six and five launches respectively. Four-hour delays raised the first to 0.5474°C against 0.5390°C for rolling. Picking one model did not resolve the tradeoff.

## Physics

The most recent 18 hours can contain too little evidence to choose between flow and solar sensitivity. The average retains uncertainty in current exposure without a fitted choice.

## Prediction

The fresh comparison improved but the delayed original gauges and whole-start uncertainty limit confidence.

## Decision

Reject a learned choice from one short window. Check the simpler average with thermal sensitivity and omitted stations.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_phaseproof.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:09:36.658694+00:00.
- 2026-12-30 · Reject a learned choice from one short window. Check the simpler average with thermal sensitivity and omitted stations. Recorded at 2026-12-30T18:14:19.555810+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-phaseproof-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-phaseproof-20261230.json)
