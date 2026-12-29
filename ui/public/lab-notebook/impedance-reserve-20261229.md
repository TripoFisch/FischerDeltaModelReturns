# Do moving-depth pressure alternatives survive mixed tides and a second grid?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-reserve-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The compact pressure approximation failed a stronger tide. A full iterative solve continued to agree with the direct calculation.

## Question

What survives when tidal range increases, an additional daily signal and a weather anomaly enter, or shoreline resolution changes?

## Method

Freeze the main comparison and all error criteria before scoring transfer. Retain the original velocity and adjusted velocity as separate controls. Use original-grid rows 97 through 602 at original quarter hours. The held scenario has a semidiurnal amplitude of 0.70 m and a diurnal amplitude of 0.20 m with phase π/3 and period 23.93447 h. Add a five-day pressure disturbance of amplitude 1,500 Pa and spatially smooth offshore-to-inshore gradient, including an inverse-barometer level at the open ocean. Use the earlier pressure-wave code and verify the forcing units and phase. Retain the same activated branch positions. This is a stress, not the weather on those dates.

As a geometric test, sample every fourth reserved row beginning with row 97 on the shoreline-refined mesh. Include the full mesh on a fixed subset if the 3 GiB limit permits. Use tide-response derivatives for each independent mode. Force the direct algorithm on any wet-mask change or disconnected forcing and record each affected interval. Do not regularize shallow depths to make an accelerated calculation pass.

Evaluate each old and new opening. Track the fraction of fully wet states qualifying for the candidate, anomalous velocities, weak-flow direction and the number of direct fallbacks. Record the same threshold failures and compare available-case errors and all-step cost, including setup. If the higher-degree space cannot be built cost-effectively, retain the direct and preconditioned comparisons.

## Measured

Accept transfer only if all input cases are supported by the direct reference and every accelerated calculation stays within the unmodified development gates, and if end-to-end time including setup decreases on the original reserved period. Record a comparison on eligible fully wet steps even if the entire cohort fails.

## Results

In 506 mixed steps on the original mesh, 343 stayed above the 0.1 m cutoff. The second-order space missed the 0.001 residual target, reaching 0.00718.

Planned workspace estimates of 3.14 and 10.23 GB excluded the compact basis on the two larger meshes before allocation. Neither has an observed result for that basis.

The iterative comparison passed on all 343, 83 and 21 eligible wet times. The full reference used all 506, 127 and 32 times, including shallow or dry events.

## Physics

The mixed tide challenges the variation around mean depth. The compact response can fit the boundary and still fail interior continuity.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Stop this reduced-space design. Test the full iterative solver with native shallow fallbacks and measured wall time.

## Limitations

The pressure scenario was chosen independently of actual meteorology. These are alternative forcings on already seen hydraulic inputs. They cannot be called a forecast holdout.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Stop this reduced-space design. Test the full iterative solver with native shallow fallbacks and measured wall time.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-reserve-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-reserve-20261229.json)
