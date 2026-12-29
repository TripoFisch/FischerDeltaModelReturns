# How much does the exact water footprint change a 14-day tide replay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rims-elevation-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A better grid alone did not make the five measured tides more accurate.

## Question

Does preserving shoreline segments and wet volume improve tides at the five interior Bay gauges, or is the geometry change too small to explain the observed tide error?

## Method

Compare the earlier 8,429-vertex model against the connected full survey, cavity and sleeve grids with ordinary nodal depth, and both simplified grids with conservative wet-volume integration. Retain the same western ocean tide, rotation, eastward wave radiation, uniform Manning coefficient and 0.5 m/s drag speed. Require all ten placements, all normalized numerical budget residuals below 10⁻⁷ and the previously registered geometric checks. Verify the legacy pressure response against its archived complex station values before scoring any new geometry. Keep every machine result with the winning rows.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

Normalize at San Francisco. Withhold it and Point Reyes from scoring. Use every eligible reading at the five interior stations, and also check simultaneous and inland subsets. Compare against the previous native-grid solver, two older rectangular survey scales, NOAA harmonic tide predictions, local harmonic fits and the last measured level.

## Measured

For the five interior water levels require the prior paired gain tests across 2023, 2024 and 2021. Equal-station whole and second-week RMS errors must fall by at least 1%, short and day-14 errors cannot grow, no site and lead band can worsen by over 5%, and the whole-period gain must persist when each launch is left out. Require no overall regression on finite readings with flags relaxed, five-hour input gaps, disjoint repeats and strict common placements. Keep stage results separate from current measurements.

Judge grid accuracy against the earlier native solution. A numerical method may only become a forecasting candidate if it separately clears the same checks against the local statistical predictor and the NOAA tide comparison. Any narrower gain must retain its scope.

## Results

The 2024 mean RMS was 15.63 cm for the earlier geometry, 16.02 cm on the full source and 15.95 cm with the shore ring and integrated volume. The published astronomical prediction had 8.23 cm and the local predictor 7.23 cm.

No fixed-drag version of the new geometry passed against the earlier coarsening in any calendar. The earlier complex station responses were reproduced before scoring the alternatives.

The 2023, 2024 and 2021 tests shared 67, 86 and 14 simulated starts respectively. Overlap between starts limits inference.

## Physics

A closer geometric representation can remove compensating errors. It does not independently set the correct damping, freshwater or wind.

## Prediction

Regressions relative to the original solution block a geometry-only accuracy claim. These years had been studied before.

## Decision

Reject the geometry-only forecast change. Preserve the mesh as a basis for further hydraulic work.

## Limitations

Tidal harmonics omit weather and a variable river inflow. The closest published prediction in this comparison is an astronomical tide, distinct from an archived hydrodynamic forecast.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · The first scoring launch stopped before comparisons on a resource path assertion. Registered the archive-first launcher and preserved all frozen methods and dates.
- 2026-12-29 · Reject the geometry-only forecast change. Preserve the mesh as a basis for further hydraulic work.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rims-elevation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rims-elevation-20261229.json)
