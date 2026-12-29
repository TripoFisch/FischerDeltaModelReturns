# Can uncertain mixing be represented as a distribution of ages?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-recovery-shape-20261229.html) · Heat loss and recovery at the Afterbay · 2026-12-29 · completed

Narrowing the water-age distribution changed error in opposite directions across seasons.

## Question

Does a smooth change in water age help the joint forecasts?

## Method

Test Erlang travel times with two and four equal stages, two unequal reservoirs, a broader two-population exponential mixture and a control with the response sign reversed. Keep one atmospheric conductance, one measured source share and one common starting storage. Compare heat weights and final-day sensitivity in all six calendars.

## Measured

Daily and day-14 error must fall at FTA and across the lower Feather in all six comparisons. No increase in combined error or site damage over 0.05°C. No additional missed or false warning under all previously registered seasonal thermal screens and measurement perturbations. Preserve exact support and all adverse results. Reviewed periods cannot justify production.

## Results

Four equal stages lowered late 2023 day-14 error from 1.276 to 1.216°C. In early 2024 they raised it from 0.800 to 0.852°C.

The broader mixture lowered early 2023 day-14 error from 1.489 to 1.478°C but raised all three later final-day errors. The two-stage version under signed air forcing passed four temperature tests and one combined test.

## Physics

Changes in age spread alter atmospheric response even with identical bulk volume and release.

## Prediction

No supported spread was adequate across the seasons and alert screens.

## Decision

Keep the sensitivity bounds and the earlier forecast.

## Limitations

Historical extension of the six earlier seasonal comparisons. Only weather information, branch temperatures, release and storage data known at forecast issue are available to the test. Dates and lower Feather outcomes have appeared in earlier work. No fresh dates, 2025, fitted reach constants or production changes. Release age, flow path and heat fluxes remain hypotheses.

The water-age response is exact only for the idealized constant flow and heat flux. Each thermal threshold indicates modeled habitat conditions. No fish or exposure response is inferred.

## Reproduction

Use python -B verify_final.py public to check the evidence. Follow reproduce.md for numerical calculations against the previous seasonal archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-recovery-shape-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-recovery-shape-20261229.json)
