# Can exact event times enlarge the fair weekly forecast comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-restore-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

Only 25 exact historical temperatures were recoverable, all at Robinson Riffle.

## Question

How many earlier weekly scores can be directly checked when retaining all original hourly readings and restoring only eligible historical gaps?

## Method

Keep earlier archived daily means and original release-aware hourly blend. Add coincident observed event values only where the earlier feed is missing and identity checks pass. Require fully observed history and target weeks. Compare exact weekly persistence, the older hourly blend and the frozen seven-day median heating adjustment on matching support across all nine sites. Report changes by site, day 14, spring and July. Keep the original readiness filter and do not allow data later than issue to initialize the forecast.

## Measured

Preserve the complete hourly comparison. Require unambiguous station, units, sample time and cross-feed agreement before treating a coincident event reading as direct support. No substitutions at unmeasured times. Report all lost sites, excluded cases, timing alternatives and shared outages. No operational change or scoring claim against an independently issued competitor.

## Results

One direct reading in 2023, two in 2024 and 22 in 2026 were present at the missing timestamps. Overlapping windows meant the 2024 records added 38 comparisons and the 2026 records five.

The nine-site median-heating error moved from 0.566°C to 0.564°C in 2024 and was about 0.575°C before and after in 2026. These are different sample sets.

## Physics

The original thermal forecast below the afterbay was already using the same water sensor. It gained no direct missing values.

## Prediction

Coverage changed without a like-for-like demonstration of numerical improvement.

## Decision

Preserve the additional comparison as evidence about reporting support only.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-restore-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-restore-20261229.json)
