# Which flow changes actually distinguish the two paths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-motion-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

The strongest 2024 gain coincided with both paths changing, but those changes were concentrated in one week.

## Question

Is the six-hour effect specific to an upstream low-flow change, a general release or a stationary spell?

## Method

At every issue classify 6-hour THA and low-flow changes using the earlier 10 m³/s and 8% change rule on the input side only. Report discharge and direction errors for neither, either, both and missing inputs by year, including opposite signs. Count distinct triggers separated by more than six hours and evaluate signed score change with individual triggers omitted.

## Measured

Use no future classification in model selection. Trigger-limited benefits demand support in three independent weeks and a better overall result. Do not promote an isolated episode.

## Results

For input histories showing a significant change on both the total and slower path, error fell from 21.71 to 10.01 m³/s. In three clusters with only the slower path changing, it fell from 12.95 to 8.71.

The 14 total-only clusters covered seven weeks. Their two estimates rounded to the same 15.17 m³/s. Low-flow-only and same-sign combined cases each occupied just one week.

## Physics

The low-flow change is the relevant mechanism. A large count of overlapping forecasts overstates independent evidence for it.

## Prediction

The direction in active cases is promising. The registered three-week trigger requirement was not met for the specific low-flow groups.

## Decision

Require more distinct upstream operations before adopting an event-specific rule.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-motion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-motion-20261229.json)
