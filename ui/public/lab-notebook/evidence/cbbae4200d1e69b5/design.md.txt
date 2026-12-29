# Correcting a forecast from mistakes already measured

A scheduled upper-river forecast starts each day with the latest measured water temperature. Carrying yesterday's error forward blindly risks applying the same correction twice. The hypothesis is that a hidden supply of heat, or an ongoing heat loss, can leave a repeating error across forecasts even after restarting from new readings. The [outlet comparison](../bay_feather_outlets_20261229/README.md) and [warm-week study](../bay_bounded_heat_20261229/README.md) motivate the test.

## Evidence available

Use only the archived forecasts in the [exposure study](../bay_spawn_exposure_20261229/README.md) and earlier daily values from each start's own history. No correction may use a date later than launch. Withhold the most recent daily observation as the default reporting guard. Also test retaining it and withholding two days. Never revise the original archived forecast in a clock stress. Its historical availability and source limitations still apply. Measured daily means use at least 18 valid hourly values. Use nominal 08 UTC daily boundaries and the source clock. Temperatures are in degrees Celsius. The two spring and July blocks have 22 and 17 starts per year.

## How each method is judged

Fit no weather or rating coefficients. Freeze all correction methods and choose a single method with 2023 only, minimizing the mean of two error ratios against the archived baseline. The two terms are equal-station root mean squared errors for all days and for day 14. Keep an option to leave the forecast untouched and prefer it on ties. Every 2024 and 2026 comparison refers to familiar examples from earlier studies. The selection is a check on the screening process, without establishing independent forecast skill.

The correction must beat the original model on both errors in both years, improve at least five of nine sites and avoid damage larger than five percent at any one site for the full fortnight. Compare against last-reading and daily-mean persistence. Preserve support and count overlapping dates. Check every year separately against the earlier [68°F comparison](../bay_bounded_heat_20261229/design.md). For that comparison a correction must avoid increasing either false calls or misses for any admissible assignment of unresolved outcomes shared by forecasts of the same endpoint. Do not change any objective, threshold, launch count or archived result.
