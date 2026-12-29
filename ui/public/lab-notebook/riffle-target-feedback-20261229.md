# Can a cooling adjustment respond to the water already achieved?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-target-feedback-20261229.html) · Hatchery temperature schedule and riffle forecasts · 2026-12-29 · completed

Accounting for current water temperature reduced the risk of imposing a second drop.

## Question

Will a physically bounded adjustment avoid counting an earlier operational change twice?

## Method

Limit each new cooling increment to the portion still needed from the measured ORF temperature. Compare rolling projection into the allowable band, finite-rate approach to the objective and a first-order lag in the reach. Report the historical comparison even if the assumed response directs heat the wrong way.

## Measured

Require all previous point, timing, exposure and paired analogue tests at Robinson Riffle. Also require lower daily and day-14 errors than the preceding clear-sky calculation in both years. Keep both exposure errors no worse than repeating yesterday's profile. No later year may select parameters or alter eligibility. Passing historical tests would support an independent validation only.

## Results

Capping the single-step correction reduced full daily error from 1.079 to 0.960°C in 2024 and 1.546 to 1.266°C in 2026. Projection into the allowed band gave 1.042 and 1.313°C.

A seven-day approach to the objective reduced the earlier 56-day result to 0.935°C in 2024 but increased its final-day error to 0.933°C against 0.639°C for the earlier analogue.

## Physics

A current observation can show that some of the scheduled change may have already occurred.

## Prediction

Limiting the change can help without identifying the mechanism or reproducing all prior tests.

## Decision

Retain capped responses for research.

## Limitations

Historical sensitivity to documented operating objectives. DWR's March 2006 Oroville plan section 1.1.2 and March 2021 drought plan establish temperature targets available before these forecasts. Actual operations, compliance and temperature at the intake are unknown. Freeze on 2023 and transfer to the previously reviewed 2024 and 2026 summers. No 2025, fresh reserve, future readings or production changes.

The pre-existing public objectives predate these starts. Cooling dates can vary with actual operations. The hatchery thermometer is a proxy and habitat thresholds are indicators only.

## Reproduction

Check the archived DWR sections in design.md and use python -B verify_final.py public. Follow reproduce.md to run the sealed numerical comparisons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-target-feedback-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-target-feedback-20261229.json)
