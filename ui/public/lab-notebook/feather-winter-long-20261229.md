# Can the two-path model improve 12-hour and two-week discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-long-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

The six-hour improvements provide little leverage over the last day of a two-week forecast.

## Question

Are gains sustained when no new upstream releases can be observed?

## Method

At 08 UTC daily launches and 12-hour rolling leads use the prior 3-hour, distributed 3–6 hour, simple two-path and earlier fallback controls. Score hours 1–336 and the last 24 hours separately, using only complete potential windows. Count each date and overlapping forecasts separately. No direct external forecast is assumed.

## Measured

Require matched improvements at every registered horizon before claiming a general gain. Report complete two-week block counts and missing support. A discharge forecast at 14 days needs more than local hydraulic timing.

## Results

Winter 2024 showed 19.72 to 19.58 m³/s at hour 12 and 158.46 to 158.45 on day 14. Holding scored 158.54 on that final day.

The 2022 winter day 14 result worsened from 48.21 to 48.24 m³/s. Only three full two-week blocks of daily starts were available per period.

## Physics

A local pulse changes water already in transit. It cannot supply an operating instruction that arrives days later.

## Prediction

The candidate did not improve day 14 consistently. Complete future calendars also have missing individual observed hours.

## Decision

Do not extend the short-lead interpretation to a two-week gain. Prioritize genuine release forecasts.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-long-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-long-20261229.json)
