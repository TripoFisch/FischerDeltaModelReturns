# Can we reproduce the original barrier behavior and three receiving gauge clocks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-control-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A seven-junction hydraulic component reproduces the earlier Eastern Scheldt control. Marollegat remains the largest miss.

## Question

Which of the existing Zeeland stage errors are reproducible with only the connected hydraulic component and the four public water-level series?

## Method

First identify the reachable graph from the Roompot barrier, including other active gates and their pools. Require no unsupported external boundary. Preserve the original repeated station assignment order and compare the two Marollegat locations. Reconcile against the prior stored scores where available, keeping its clock convention separate.

Use the original 1,800 m width, −7.5 m sill, 0.82 effective open multiplier and 2.75 m closure trigger. Include an exterior-as-interior stage control and use the earlier public Pia warning as a distinct closure sensitivity only if its source and timing are verified. Do not move the start from a failed or poorly initialized storm.

Use the repository's Saint-Venant binding and gate operation code on a graph-complete Eastern Scheldt component including the Veerse Meer and Zandkreek connection. Keep the corresponding channels, storage, friction, step, initial state, gauge mapping and closure rule unchanged. Validate exterior-only forcing and the original component baseline before any gate experiments. Leave the live network unchanged.

Score astronomical and storm tide together on all available native observation instants at Roompot Binnen, Stavenisse and Marollegat. Only the exterior level at Roompot Buiten drives the model. Inspect units, timestamps, missing or flagged samples, duplicates, stale values and coverage. Do not fill target gaps. Keep a separate same-step comparison with earlier interpolation practices. Three-point station means give each station equal weight. Report RMSE, bias, centered error, high and low values, peak times, and discharge closure state. For the ordinary replay include early and late halves and paired flood and ebb directions. Use model outputs at the same clock for every method. No test-set bias correction.

Check sensitivity to missing or questionable measurements and an explicit time-step sensitivity if supported. Report sealed-flow leakage, positive discharge work under passive operation, nonfinite or unstable runs and changes to gate timing. Compare with carrying the exterior level directly inland. Treat no-regression in closure count, a reduction of at least 1 percent in equal-station 14-day error and storm error, and no station deterioration beyond 5 percent as minimum evidence for further testing. No deployment or adjustment to pass these checks.

## Measured

Print all station and date results, adverse metrics and incompleteness. Require at least 90 percent paired records at each location and check primary reductions using quality-supported values. Reject for unstable runs, target use as forcing, inconsistent closure behavior or use of a later observed value in a real-time claim. Tests on these previously examined windows alone cannot promote a physical law.

## Results

The original interpolated scores at all three sites agreed within 0.1 mm. Only Roompot Buiten supplied stage. Zandkreeksluis, Veerse Meer and all connected pools remained active.

On continuous ordinary forcing, the equal-gauge RMS average was 54.20 cm for Sturgeon and 51.35 cm for carrying the exterior level inland. During Pia the corresponding errors were 49.14 and 72.25 cm.

Marollegat missed by 110.20 cm in the continuous ordinary test. The modeled window high was about a metre too low and 160 minutes late. Eleven of the 12 eastern channel sections lack a direct survey.

The original control closed once in Pia for 66 steps of five minutes. The closed gate passed no flow. The earlier warning policy was outside this comparison.

## Physics

The two configured Marollegat sites map to the same terminal section. A later crest in one window does not establish a universal phase delay.

## Prediction

The replay beats copying the entrance during the storm but loses on ordinary tide. No meteorological forecast was evaluated.

## Decision

Keep the full connected component as a control. Reconstruct the eastern channel and tidal storage against measured terrain before changing the gate.

## Limitations

These are hydrodynamic reconstructions on short windows. The exterior inside any time step is an input from the measured series and not a forecast. The three receiving gauges represent point stages at fixed instrument locations, not section flow or salt.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the full connected component as a control. Reconstruct the eastern channel and tidal storage against measured terrain before changing the gate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-control-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-zeeland-control-20261229.json)
