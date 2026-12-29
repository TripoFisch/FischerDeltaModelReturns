# Does the constriction between the two ends delay heating?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-serial-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

Computing river temperature directly from two linked reservoirs missed more than the original forecast in every season.

## Question

Can routing water through a northern pool and then a southern one improve the river prediction?

## Method

Test two well mixed pools in series using fixed north volume fractions of one third, one half and one fifth against a single pool. At the start solve for the equilibrium forcing that would hold the inferred return at the reported water volume and flow. Let projected GEFS air deviations and predicted flow change the balance. Use the recorded ORF thermometer as an uncertain inlet proxy. Compare earlier persistence and branch controls.

## Measured

Require improvement in full and final-day root mean square error at FTA and across the three lower Feather sites, no worsening in the nine-site aggregate, no site more than 0.05°C worse and no additional weekly warm misses or false alarms in each later summer. Retain timing, coverage and uncertainty checks. Gains on reviewed dates alone require a new test before deployment.

## Results

Direct serial storage with the low branch kept near its present flow raised three-station error from 1.421 to 1.771°C in 2023. In 2024 it rose from 0.809 to 1.048°C and in 2026 from 0.782 to 1.262°C.

A single directly modeled reservoir still gave 0.981 and 1.179°C in the later years. Relative to that version, the direct two-reservoir change made both years worse.

## Physics

The constriction may delay passage but the temperature of the inlet, release schedule and heating remain uncertain.

## Prediction

Replacing the entire existing heat forecast did not improve the comparison.

## Decision

Reject the direct serial forecast and evaluate the isolated pathway difference separately.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-serial-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-serial-20261229.json)
