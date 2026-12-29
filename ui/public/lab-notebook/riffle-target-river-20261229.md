# Does the riffle track the full source change or just the smaller hatchery release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-target-river-20261229.html) · Hatchery temperature schedule and riffle forecasts · 2026-12-29 · completed

Applying the scheduled step to all water at once worsened the final-day forecast.

## Question

Does the scheduled change propagate through the shared diversion supply?

## Method

Primary candidate adds the change in the documented daily target to the previous clear-sky forecast, reduced by its modeled heat exchange along the reach. Test the measured hatchery flow fraction alone as an alternative, plus a half change and the wrong-sign control. Hold any unsupported branch at the earlier forecast.

## Measured

Require all previous point, timing, exposure and paired analogue tests at Robinson Riffle. Also require lower daily and day-14 errors than the preceding clear-sky calculation in both years. Keep both exposure errors no worse than repeating yesterday's profile. No later year may select parameters or alter eligibility. Passing historical tests would support an independent validation only.

## Results

The full response gave final-day error of 1.128°C and 1.758°C against 0.938 and 1.644°C for the previous calculation. Using only the smaller measured hatchery share yielded 0.879 and 1.600°C.

That share was 13.7% and 15.6% at the median later launch. Applying the change with the opposite sign increased full daily errors to 1.798 and 1.763°C.

## Physics

The hatchery flow is only part of the low-flow branch. A shared upstream supply could change more of the river than this fraction represents.

## Prediction

The full abrupt response failed. The flow-share alternative did not preserve prior accuracy.

## Decision

Reject a fixed full step in the river model.

## Limitations

Historical sensitivity to documented operating objectives. DWR's March 2006 Oroville plan section 1.1.2 and March 2021 drought plan establish temperature targets available before these forecasts. Actual operations, compliance and temperature at the intake are unknown. Freeze on 2023 and transfer to the previously reviewed 2024 and 2026 summers. No 2025, fresh reserve, future readings or production changes.

The pre-existing public objectives predate these starts. Cooling dates can vary with actual operations. The hatchery thermometer is a proxy and habitat thresholds are indicators only.

## Reproduction

Check the archived DWR sections in design.md and use python -B verify_final.py public. Follow reproduce.md to run the sealed numerical comparisons.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-target-river-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-target-river-20261229.json)
