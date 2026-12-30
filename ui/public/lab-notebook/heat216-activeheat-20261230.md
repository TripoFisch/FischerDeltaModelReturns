# Can the measured response to sunlight reveal active thermal storage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-activeheat-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The fitted response to sunlight alone could not determine how quickly the thermometer should return to the computed channel temperature.

## Question

Does the same column of water respond to a pulse of sunshine and to the slower atmospheric loss of a temperature difference?

## Method

The fitted lagged solar signal uses the depth averaged across the entire channel width and length. A thermometer nearer a bank may respond to a shallower layer. Moving water can also suppress that response. The nonnegative solar coefficient from the pre-issue joint response is a dimensionless proxy for the strength of this coupling. It is not a depth measurement.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

Across fresh launches, inferred solar response ranged from 0.012 to 3.920 times the simple column response, with median 1.057. All 94 combinations supported the fit.

Using that gain in both decay terms reduced 0.5279°C to 0.5264°C in the earlier six but increased 0.7042°C to 0.7123°C at ten. Neither the strong-only nor the weak-only version passed the late and uncertainty tests.

## Physics

Daytime thermal variation depends on turbidity, exposure, circulation and instrument location. The response ratio cannot be interpreted as an identified physical depth.

## Prediction

The measured response is portable as a diagnostic. Its assignment to both heat memory and relaxation is unsupported.

## Decision

Reject transferring the raw solar response directly to both clocks. Test their roles separately in the two-component calculation.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_activeheat.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:09:50.261946+00:00.
- 2026-12-30 · Reject transferring the raw solar response directly to both clocks. Test their roles separately in the two-component calculation. Recorded at 2026-12-30T18:14:33.123442+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-activeheat-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-activeheat-20261230.json)
