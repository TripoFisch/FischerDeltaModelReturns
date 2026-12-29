# Would the physical barrier opening fix the Eastern Scheldt tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-gate-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The finished opening and overhead beam helped the average on both replays. Increased error at Roompot and worse levels during closure block promotion.

## Question

Does representing all 62 openings and the real upper beam improve the three Zeeland stage records without degrading the storm response?

## Method

Use the historic design at 39.5 m clear width per opening and an upper beam underside of +1 m, checked against the RWS design plan and independent documentation. The primary area below approximate mean sea level is the 17,600 m² reported in Delft Hydraulics Z88. Use equal effective sill elevation at that width. Treat MSL and NAP as approximately coincident with sensitivity to a 0.1 m discrepancy in both directions. A later secondary area of about 17,900 m² is a documented geometry sensitivity, never a fit.

Keep the original coefficient in the geometry-only case. Also evaluate the upper beam alone, the updated width and depth alone, the coefficient alone and the combination using a unit gross coefficient suggested by the M1001 completed gaps. Check a conservative separate aperture estimate from the 1:40 flume's complete sill-beam coefficient near 0.92. Retain the existing high-side wet opening evaluation for the primary pair. Do not infer useful error improvement from an altered closure time alone.

Use the repository's Saint-Venant binding and gate operation code on a graph-complete Eastern Scheldt component including the Veerse Meer and Zandkreek connection. Keep the corresponding channels, storage, friction, step, initial state, gauge mapping and closure rule unchanged. Validate exterior-only forcing and the original component baseline before any gate experiments. Leave the live network unchanged.

Score astronomical and storm tide together on all available native observation instants at Roompot Binnen, Stavenisse and Marollegat. Only the exterior level at Roompot Buiten drives the model. Inspect units, timestamps, missing or flagged samples, duplicates, stale values and coverage. Do not fill target gaps. Keep a separate same-step comparison with earlier interpolation practices. Three-point station means give each station equal weight. Report RMSE, bias, centered error, high and low values, peak times, and discharge closure state. For the ordinary replay include early and late halves and paired flood and ebb directions. Use model outputs at the same clock for every method. No test-set bias correction.

Check sensitivity to missing or questionable measurements and an explicit time-step sensitivity if supported. Report sealed-flow leakage, positive discharge work under passive operation, nonfinite or unstable runs and changes to gate timing. Compare with carrying the exterior level directly inland. Treat no-regression in closure count, a reduction of at least 1 percent in equal-station 14-day error and storm error, and no station deterioration beyond 5 percent as minimum evidence for further testing. No deployment or adjustment to pass these checks.

## Measured

Print all station and date results, adverse metrics and incompleteness. Require at least 90 percent paired records at each location and check primary reductions using quality-supported values. Reject for unstable runs, target use as forcing, inconsistent closure behavior or use of a later observed value in a real-time claim. Tests on these previously examined windows alone cannot promote a physical law.

## Results

The 62 spans and overhead beam with the existing 0.82 multiplier changed ordinary mean error from 54.20 to 51.06 cm on the fully supported restart. Pia changed from 49.14 to 47.86 cm. The direction of both changes held at half step.

Roompot error rose 5.43% over the original common-clock window, exceeding the 5% limit. With verified boundary support after spin-up it rose 3.65%, and during Pia it rose 4.96%.

The two cases closed on identical clocks. During that closed interval the average error increased from 41.17 to 46.04 cm despite zero leakage. The state before closure matters.

Changing the coefficient alone or using a larger aperture and a unit coefficient also failed station safeguards.

## Physics

A real overhead beam and the measured total width are defensible. The geometry cannot replace omitted upstream cross sections or flats.

## Prediction

These existing windows show a local gain and an adverse response. Neither is a prospective 14-day result.

## Decision

Keep the geometry-only option for survey-based tests. Leave the operational gate unchanged.

## Limitations

These are hydrodynamic reconstructions on short windows. The exterior inside any time step is an input from the measured series and not a forecast. The three receiving gauges represent point stages at fixed instrument locations, not section flow or salt.

The structural opening area can differ from an effective aperture through the combined approach and exit channels. The pressure reference at a distant instrument can include bed and curvature effects.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the geometry-only option for survey-based tests. Leave the operational gate unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-gate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-zeeland-gate-20261229.json)
