# How much does the exact water footprint change a 14-day tide replay?

Does preserving shoreline segments and wet volume improve tides at the five interior Bay gauges, or is the geometry change too small to explain the observed tide error?

## Design

Compare the earlier 8,429-vertex model against the connected full survey, cavity and sleeve grids with ordinary nodal depth, and both simplified grids with conservative wet-volume integration. Retain the same western ocean tide, rotation, eastward wave radiation, uniform Manning coefficient and 0.5 m/s drag speed. Require all ten placements, all normalized numerical budget residuals below 10⁻⁷ and the previously registered geometric checks. Verify the legacy pressure response against its archived complex station values before scoring any new geometry. Keep every machine result with the winning rows.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

Normalize at San Francisco. Withhold it and Point Reyes from scoring. Use every eligible reading at the five interior stations, and also check simultaneous and inland subsets. Compare against the previous native-grid solver, two older rectangular survey scales, NOAA harmonic tide predictions, local harmonic fits and the last measured level.

## Evidence and decision

For the five interior water levels require the prior paired gain tests across 2023, 2024 and 2021. Equal-station whole and second-week RMS errors must fall by at least 1%, short and day-14 errors cannot grow, no site and lead band can worsen by over 5%, and the whole-period gain must persist when each launch is left out. Require no overall regression on finite readings with flags relaxed, five-hour input gaps, disjoint repeats and strict common placements. Keep stage results separate from current measurements.

Judge grid accuracy against the earlier native solution. A numerical method may only become a forecasting candidate if it separately clears the same checks against the local statistical predictor and the NOAA tide comparison. Any narrower gain must retain its scope.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

Tidal harmonics omit weather and a variable river inflow. The closest published prediction in this comparison is an astronomical tide, distinct from an archived hydrodynamic forecast.
