# Do upstream steps persist long enough to justify a different inflow forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-duration-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

A portable stable-step detector passed the initial group screen but only one primary site had a full-period gain above 1%.

## Question

Can a river model distinguish sustained changes at a controlled boundary from isolated pulses without accepting a site-specific rule?

## Method

Apply each rule separately to the incoming gauges before routing their full hydrographs through the earlier paths. Retain one common receiving-gauge anchor and in-transit accounting.

Use only existing role metadata and trailing discharge. No gauge names enter the trial forecast.

## Measured

Evaluate the earlier sites, windows and exclusions. Require the prior group tests and separately count changes larger than 1% at both horizons.

## Results

Vernalis first-day RMSE fell from 4.541 to 1.993 cubic metres per second on the pooled score and improved on all seven starts.

Colusa first-day error improved on one start only. Its full error rose 4.39%. Stevinson first-day error rose 10.88%.

The role-based rule achieved larger aggregate gains but improved only two of the four primary sites over two weeks.

## Physics

Using one continuation per feeder preserved the signed water ledger across all 105 cases. A release label could also describe a head gauge without a known operator.

## Prediction

Stable steps reduced normalized error by 20.26% on day one and 1.05% over two weeks at the four primary sites. The other nine improved by 16.53% and 0.84%.

## Decision

Keep the step rule as a shadow candidate only. Check the confidence of its gains under realistic differences in dates, input age and gauge error.

## Limitations

A boundary labeled release can be a gauged head without a controlled dam. The metadata rule is a test of portability, with no assumption that an operator kept the release fixed.

Small positive changes at Marysville and Ripon helped the numerical screen. Sensor uncertainty and date dependence may exceed those effects. No as-issued forecast or agency comparison was possible.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:10 UTC.
- 2026-12-30 · Closed at 18:11 UTC. Keep the step rule as a shadow candidate only. Check the confidence of its gains under realistic differences in dates, input age and gauge error.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-duration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-duration-20261230.json)
