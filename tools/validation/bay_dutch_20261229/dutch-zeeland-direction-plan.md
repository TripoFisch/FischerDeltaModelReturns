# Should ebb and flood see a different opening at the same barrier?

Does a parallel-channel, direction-sensitive gate improve on a single effective opening when the measured downstream surface and return-flow losses matter?

## Design

Keep the same 62 clear openings split among Hammen 15, Schaar 16 and Roompot 31. Apply only externally documented cleared widths and total area. Allocate the wet area approximately using relative pre-pier sizes from the survey literature where exact beam-by-beam elevations cannot be established. Retain the same external nodes. This equivalent parallel structure cannot predict transverse flow or individual bay water levels.

Use the original open geometry and the 17,600 m² geometry as controls. Test the two directions of the physically measured M1001 detail coefficients once per channel, without multiplying by the 1:40 multiplier or copying prototype values into the device. Contrast the high-side native opening with a downstream-level area estimate and a symmetric area between them. If a lagged geometry is needed, compute its control from model states at the preceding step, never measured target levels. Check the time-stepping sensitivity. Require the same flux through the two sides of each gate.

Use the repository's Saint-Venant binding and gate operation code on a graph-complete Eastern Scheldt component including the Veerse Meer and Zandkreek connection. Keep the corresponding channels, storage, friction, step, initial state, gauge mapping and closure rule unchanged. Validate exterior-only forcing and the original component baseline before any gate experiments. Leave the live network unchanged.

Score astronomical and storm tide together on all available native observation instants at Roompot Binnen, Stavenisse and Marollegat. Only the exterior level at Roompot Buiten drives the model. Inspect units, timestamps, missing or flagged samples, duplicates, stale values and coverage. Do not fill target gaps. Keep a separate same-step comparison with earlier interpolation practices. Three-point station means give each station equal weight. Report RMSE, bias, centered error, high and low values, peak times, and discharge closure state. For the ordinary replay include early and late halves and paired flood and ebb directions. Use model outputs at the same clock for every method. No test-set bias correction.

Check sensitivity to missing or questionable measurements and an explicit time-step sensitivity if supported. Report sealed-flow leakage, positive discharge work under passive operation, nonfinite or unstable runs and changes to gate timing. Compare with carrying the exterior level directly inland. Treat no-regression in closure count, a reduction of at least 1 percent in equal-station 14-day error and storm error, and no station deterioration beyond 5 percent as minimum evidence for further testing. No deployment or adjustment to pass these checks.

## Evidence and decision

Print all station and date results, adverse metrics and incompleteness. Require at least 90 percent paired records at each location and check primary reductions using quality-supported values. Reject for unstable runs, target use as forcing, inconsistent closure behavior or use of a later observed value in a real-time claim. Tests on these previously examined windows alone cannot promote a physical law.

## Calendar and protection

Work only on the four named RWS gauges from the existing Zeeland checks. Use Storm Pia from 20 December 2023 00 UTC, score 21 December through 23 December 12 UTC. Use the ordinary comparison from 22 November 2026 00 UTC, score 24 November through 8 December 00 UTC. Include up to one day before the ordinary start and one hour after the end for boundary support only as in the earlier replay. No 2025, C97 or other holdout data. Preserve historical controls, raw data and operational code. Run calculations on the designated local guest only. Both windows were studied before. These are hydrodynamic replays with measured exterior stage, never issue-time forecasts.

## Limits

These are hydrodynamic reconstructions on short windows. The exterior inside any time step is an input from the measured series and not a forecast. The three receiving gauges represent point stages at fixed instrument locations, not section flow or salt.

The area law and three-dimensional effective coefficient depend on head definitions. Local flow direction across an individual bay is not measured in this replay.
