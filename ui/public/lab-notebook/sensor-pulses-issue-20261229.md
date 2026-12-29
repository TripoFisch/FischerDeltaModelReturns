# Could a reporting delay invalidate apparent gains from denser readings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-issue-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

All 117 launches retained the same new predictor histories after later thermometer readings were removed.

## Question

Do restored clocks and new predictors use only the intended issue-side histories?

## Method

Remove subsequent readings before each launch and verify predictor invariance. Check what remains when the newest observation is unavailable at issue. Count cases requiring a recovered prior value. Preserve alternate day boundary results and report complete-only versus unflagged records. The parent model is fixed and retains its original pre-issue values.

## Measured

Preserve the complete hourly comparison. Require unambiguous station, units, sample time and cross-feed agreement before treating a coincident event reading as direct support. No substitutions at unmeasured times. Report all lost sites, excluded cases, timing alternatives and shared outages. No operational change or scoring claim against an independently issued competitor.

## Results

The separately reported Riffle series met the 500-value test before 32 of 39 launches each year. No primary full-week history survives removal of its last sample.

Removing flagged targets left 801 dense 2024 comparisons and 441 in 2026. Shifting the target by one hour moved selected error from 0.619°C to 0.620°C and from 0.628°C to 0.631°C.

## Physics

Correct order of measurement, issue and evaluation prevents future input. Receipt time for individual historical water observations remains unknown.

## Prediction

The clock shift does not explain the earlier failures and a missing final sample still breaks strict live availability.

## Decision

Preserve launch-side checks and label all comparisons as historical replays.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-issue-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-issue-20261229.json)
