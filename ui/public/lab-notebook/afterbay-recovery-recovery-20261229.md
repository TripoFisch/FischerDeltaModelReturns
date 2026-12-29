# Can a reservoir forget an old cold spell as water leaves?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-recovery-recovery-20261229.html) · Heat loss and recovery at the Afterbay · 2026-12-29 · completed

Limiting cold memory by water replacement improved later daily errors and hurt the earlier ones.

## Question

Is the coldest projected air departure too persistent when release water replaces stored water?

## Method

The primary memory at each lead is the smaller of today's air departure, zero and the previous cold anomaly attenuated by the exponential of negative measured starting outflow divided by volume in day units. Use the difference between two and one continuously mixed basins. Test the two-way response and a cold-only comparison, a permanent cold record and fixed one-, three- and seven-day decay.

## Measured

Daily and day-14 error must fall at FTA and across the lower Feather in all six comparisons. No increase in combined error or site damage over 0.05°C. No additional missed or false warning under all previously registered seasonal thermal screens and measurement perturbations. Preserve exact support and all adverse results. Reviewed periods cannot justify production.

## Results

The primary method lowered lower Feather daily error from 1.033 to 1.011°C, 0.791 to 0.782°C and 0.945 to 0.928°C in the three late seasons. Its early 2023 and 2024 errors rose from 1.421 to 1.433°C and 0.809 to 0.819°C.

Only two of six temperature comparisons passed. The permanent minimum and three- and seven-day alternatives passed three each. No cold-only version met both temperature and warning requirements in any period.

## Physics

A constant rate of replacement does not establish the recovery of the effective forcing. The calculation may apply thermal memory twice.

## Prediction

The daily gains did not carry through to warnings.

## Decision

Retain the previous forecasts.

## Limitations

Historical extension of the six earlier seasonal comparisons. Only weather information, branch temperatures, release and storage data known at forecast issue are available to the test. Dates and lower Feather outcomes have appeared in earlier work. No fresh dates, 2025, fitted reach constants or production changes. Release age, flow path and heat fluxes remain hypotheses.

The water-age response is exact only for the idealized constant flow and heat flux. Each thermal threshold indicates modeled habitat conditions. No fish or exposure response is inferred.

## Reproduction

Use python -B verify_final.py public to check the evidence. Follow reproduce.md for numerical calculations against the previous seasonal archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-recovery-recovery-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-recovery-recovery-20261229.json)
