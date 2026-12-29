# Can a reservoir calculation conserve heat as it moves through the pools?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-budget-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

The finite-volume heat calculation balances the inflow, outflow and surface flux within numerical precision.

## Question

Do the heat totals and the equilibrium solution survive changing flow, exchange and timestep?

## Method

Test a fully implicit finite-volume step for one and two basins with and without a separate atmospheric layer. Exercise constant forcing, cooling and heating, no release, fast exchange and isolated surface heat. Compare the bulk solution to a one-box analytical step. Bound extrema and verify explicit budgets through each timestep.

## Measured

Require conservation at numerical tolerance with explicit atmospheric and volumetric terms, sign and invariance checks and convergence to the one-box analytical solution. Retain the old prediction for unsupported temperatures, volume or mixing.

## Results

The maximum synthetic conservation residual across the nine geometries was 1.04 × 10⁻¹⁴°C or less after dividing by total volume. The coupled stationary solution remained within 3.1 × 10⁻¹⁴°C of its starting temperature.

A strong synthetic heating step with an analytical solution had 0.762°C error at one step per day, 0.119°C at eight and 0.0077°C at 128. Invalid inlet, zero return and zero storage preserve the earlier river estimate.

## Physics

Internal exchange heats one layer by the amount lost by the other. This conservation property does not fix unknown heat fluxes or layer thickness.

## Prediction

The numerical tests establish method behavior, without validating actual release temperatures.

## Decision

Keep the heat and equilibrium checks for further research.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-budget-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-budget-20261229.json)
