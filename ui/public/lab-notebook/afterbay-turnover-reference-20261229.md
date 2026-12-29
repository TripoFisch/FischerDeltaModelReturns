# Can both temperature studies share an atmospheric response check?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-reference-20261229.html) · Temperature and turnover in two Feather seasons · 2026-12-29 · completed

Both earlier calendar comparisons reproduced using identical daily forecasts and water inputs.

## Question

Are the inputs and earlier air-only calculations exactly comparable across the two seasonal calendars?

## Method

Restore all three years at the original 39 and 111 launch times, including the spring branch model and autumn pulse. Use a constant flow equal to the latest measured sum of the three branches. Compare a mixed and a serial response with the existing code including support masks, then check the new calculation against the same path at the same timestep. Do not use any new observed temperature after launch.

## Measured

Reproduce earlier scores and corrections to numerical tolerance. Reconstruct physically altered starts separately from unsupported fallbacks, issue clocks and candidate perturbations.

## Results

Across the six combinations of season and year, 426 of 450 launch states passed the input gate. The earlier temperature scores and the later air-only response agreed within 10⁻¹⁰°C.

At the same 12 steps per day the maximum departure between the independent pathway calculation and previous equations was below 4.6 × 10⁻¹⁴°C. The original exact-copy assertion was retained.

## Physics

Release temperature, volume and branch agreement can fail independently. The comparison leaves unsupported states at the original forecast.

## Prediction

The aligned historical forecasts are suitable for a paired sensitivity comparison. They cannot establish real-time data delivery.

## Decision

Keep the shared numerical and timing tests.

## Limitations

Six historical transfer combinations in 2023, 2024 and 2026 across the earlier May–July and August–November forecasts. Forecast starts and all outcomes were reviewed in prior studies. Test a mechanism without claiming new verification dates. No satellite values, future discharge, date-specific switches, held-back windows or fitted station offsets enter a predictor. These experiments will not change production.

These launch periods have appeared in previous studies. Sensor delivery times, temperature at withdrawal and heat fluxes are not resolved. No operating change.

## Reproduction

Use python -B verify_final.py public to verify the evidence and follow reproduce.md to restore the seasonal archives and exact-copy replay.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-turnover-reference-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-turnover-reference-20261229.json)
