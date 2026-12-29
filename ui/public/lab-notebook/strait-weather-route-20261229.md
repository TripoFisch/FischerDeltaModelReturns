# Does the offshore weather correction travel through the inlet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-weather-route-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A forecast pressure change imposed only at San Francisco improved inland water levels but did little for their difference.

## Question

Does the offshore weather correction travel through the inlet?

## Method

Inject a common pressure correction at San Francisco only after launch and run the native hydraulics. Use the independently registered seven-day damping on a 24-hour pressure response, linearly interpolating between hourly values on the 900-second solver clock. Ramp from zero correction at issue to the calculated first-hour value. Leave both earlier spinup periods unchanged.

Compare the pressure addition against each exact unforced geometry from the two-shore trial. Test the complete undamped pressure correction and a linearly fading correction on the original extended geometry separately as alternatives to the exponential weight. The forward pressure field comes only from the recorded forecast. Keep public references and the measured pressure check distinct.

## Measured

Retain the original 12 seasonal launches plus the 13 shifted GEFS starts, no overlapping 14-day targets. Keep DWR hourly Freeport and Vernalis flows under a fixed PST interpretation and the same checks as the separate archive comparison. Require exact UTC overlap, a common valid 90% of each target band for stage, no clipping or interpolating observed records, at least four usable launches per year and one decision per year. Keep original and shifted calendar summaries. Every comparison on previously viewed years is developmental.

Compute absolute and centered RMSE, MAE and signed bias for both stations. Derive matched head difference on NAVD88, positive from Martinez to Port Chicago. Require 1% station-mean gain over the designated parent on all 14 days and week two, no increase in the first 48 hours or day 14, no 5% station or band increase and a full-period gain with each launch removed. Reject a transferred improvement if any arm fails hydraulically. Keep non-matching cases visible. Compare to each independently reconstructed local 56-line tide and the published harmonic, with no absolute rival claim where support differs.

## Results

On the mapped route, the weighted pressure response brought two-station 14-day RMSE from 12.49 to 11.90 cm in 2023 and from 12.24 to 11.63 cm in 2024.

Head RMSE changed from 4.06 to 4.05 cm and 4.01 to 4.00 cm. Full pressure and linear weighting also improved the earlier route’s water levels.

## Physics

A broad atmospheric disturbance can move both stations together. The unchanged head offers little evidence of improved flow.

## Prediction

The mapped inlet treatment passed both seasonal water-level tests and did not resolve current errors.

## Decision

Preserve the atmospheric inlet trial for a new season. Do not infer better salt transport from the water levels.

## Limitations

The gauge location and measurement support differ from the hydraulic sections. Velocity errors against a side-facing beam cannot validate section discharge. Two prior years and one reduced corridor do not establish regional transfer.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the atmospheric inlet trial for a new season. Do not infer better salt transport from the water levels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-weather-route-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-weather-route-20261229.json)
