# Should ebb and flood see a different opening at the same barrier?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-direction-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Giving the three barrier gaps separate ebb and flood responses did not resolve the inside-gauge regression.

## Question

Does a parallel-channel, direction-sensitive gate improve on a single effective opening when the measured downstream surface and return-flow losses matter?

## Method

Keep the same 62 clear openings split among Hammen 15, Schaar 16 and Roompot 31. Apply only externally documented cleared widths and total area. Allocate the wet area approximately using relative pre-pier sizes from the survey literature where exact beam-by-beam elevations cannot be established. Retain the same external nodes. This equivalent parallel structure cannot predict transverse flow or individual bay water levels.

Use the original open geometry and the 17,600 m² geometry as controls. Test the two directions of the physically measured M1001 detail coefficients once per channel, without multiplying by the 1:40 multiplier or copying prototype values into the device. Contrast the high-side native opening with a downstream-level area estimate and a symmetric area between them. If a lagged geometry is needed, compute its control from model states at the preceding step, never measured target levels. Check the time-stepping sensitivity. Require the same flux through the two sides of each gate.

Use the repository's Saint-Venant binding and gate operation code on a graph-complete Eastern Scheldt component including the Veerse Meer and Zandkreek connection. Keep the corresponding channels, storage, friction, step, initial state, gauge mapping and closure rule unchanged. Validate exterior-only forcing and the original component baseline before any gate experiments. Leave the live network unchanged.

Score astronomical and storm tide together on all available native observation instants at Roompot Binnen, Stavenisse and Marollegat. Only the exterior level at Roompot Buiten drives the model. Inspect units, timestamps, missing or flagged samples, duplicates, stale values and coverage. Do not fill target gaps. Keep a separate same-step comparison with earlier interpolation practices. Three-point station means give each station equal weight. Report RMSE, bias, centered error, high and low values, peak times, and discharge closure state. For the ordinary replay include early and late halves and paired flood and ebb directions. Use model outputs at the same clock for every method. No test-set bias correction.

Check sensitivity to missing or questionable measurements and an explicit time-step sensitivity if supported. Report sealed-flow leakage, positive discharge work under passive operation, nonfinite or unstable runs and changes to gate timing. Compare with carrying the exterior level directly inland. Treat no-regression in closure count, a reduction of at least 1 percent in equal-station 14-day error and storm error, and no station deterioration beyond 5 percent as minimum evidence for further testing. No deployment or adjustment to pass these checks.

## Measured

Print all station and date results, adverse metrics and incompleteness. Require at least 90 percent paired records at each location and check primary reductions using quality-supported values. Reject for unstable runs, target use as forcing, inconsistent closure behavior or use of a later observed value in a real-time claim. Tests on these previously examined windows alone cannot promote a physical law.

## Results

On the continuous ordinary replay, mean errors were 50.08, 50.12 and 50.17 cm for the higher, averaged and lower surfaces, versus 50.08 cm for a single unit-coefficient opening.

At Roompot the high-side version raised the ordinary error by 23.45% and the storm error by 15.71% versus the current control. The other surface conventions failed the same protection.

The flow at the Roompot channel end and barrier agreed to better than 0.000001 m³/s across the main tests. No closed-flow leakage was measured.

## Physics

The equivalent section keeps a single pressure drop and shared flux. It cannot resolve individual approach currents, transverse gradients or mixing between gaps.

## Prediction

Changing the direction law adds little to a uniform opening and does not satisfy the agreed field safeguards.

## Decision

Reject transfer of these three equivalent-gap variants. Test upstream terrain independently.

## Limitations

These are hydrodynamic reconstructions on short windows. The exterior inside any time step is an input from the measured series and not a forecast. The three receiving gauges represent point stages at fixed instrument locations, not section flow or salt.

The area law and three-dimensional effective coefficient depend on head definitions. Local flow direction across an individual bay is not measured in this replay.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject transfer of these three equivalent-gap variants. Test upstream terrain independently.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-direction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-zeeland-direction-20261229.json)
