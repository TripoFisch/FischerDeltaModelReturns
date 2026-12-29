# Does the public operating objective predict the measured hatchery temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-target-release-20261229.html) · Hatchery temperature schedule and riffle forecasts · 2026-12-29 · completed

The historical objective improved the hatchery forecast across both summers and the September transition.

## Question

Do known future thermal steps improve estimates against the measured ORF thermometer?

## Method

Compare latest daily mean, nominal objective, the full scheduled change applied to the measured temperature and projecting a fixed initial value onto the new target band. Include partial delivery and delayed cooling. Examine errors across the whole season and around future target changes. Keep windows in the test even when no step is due.

## Measured

A useful upstream forecast should reduce daily and final-day error against holding the measured daily mean during the whole season and across the September changeover, in each later year.

## Results

Moving to the published objective reduced daily error at ORF from 1.261 to 0.985°C in 2024 and from 1.333 to 1.202°C in 2026. Final-day errors fell from 1.122 to 0.946°C and 1.431 to 1.142°C.

For forecasts reaching the September change, corresponding day-14 errors fell from 2.181 to 1.038°C and from 2.419 to 1.055°C. Applying the full change again worsened daily error in 2026.

## Physics

Hatchery temperature appears related to the documented calendar. Individual operating dates remain unknown.

## Prediction

The source forecast beat its historical controls but a separate downstream test is needed.

## Decision

Keep a historical objective forecast as an upstream research benchmark.

## Limitations

Historical sensitivity to documented operating objectives. DWR's March 2006 Oroville plan section 1.1.2 and March 2021 drought plan establish temperature targets available before these forecasts. Actual operations, compliance and temperature at the intake are unknown. Freeze on 2023 and transfer to the previously reviewed 2024 and 2026 summers. No 2025, fresh reserve, future readings or production changes.

The pre-existing public objectives predate these starts. Cooling dates can vary with actual operations. The hatchery thermometer is a proxy and habitat thresholds are indicators only.

## Reproduction

Check the archived DWR sections in design.md and use python -B verify_final.py public. Follow reproduce.md to run the sealed numerical comparisons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-target-release-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-target-release-20261229.json)
