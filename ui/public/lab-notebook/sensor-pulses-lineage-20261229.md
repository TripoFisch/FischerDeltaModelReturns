# Which quarter-hour files were already present in the hourly forecast archive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-lineage-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

A parser mismatch revealed that three apparent hourly records were already samples of the same event series.

## Question

Could an apparent cross-feed confirmation be a comparison of one record to itself?

## Method

After the development parser rejected a duration mismatch, inspect the original early archive queries and dates of station operation. FTA, FOW and GRL originally used event-mode values on the hour. Use their original full series, independently check the 2023 repeated queries, retain original FRA event files and skip further retrievals. KWK and BND have only historical event support outside these dates. Preserve the first seal and replace only input assembly. Keep the 2024 and 2026 dense comparisons untouched until model selection.

## Measured

A repeated download can corroborate source stability only. Every forecast record derived from the same data must be identified. Do not claim independent event verification of identical files.

## Results

The three repeated 2023 queries matched all 7,644 overlapping temperatures below Thermalito, 7,672 at the wildlife area and 7,636 at Gridley.

We preserved the failed duration assumption, recorded the corrected source relationship, and verified every earlier hourly value and flag in all three years before reusing the actual event data.

## Physics

Exact repetition supports source consistency. The three comparisons cannot establish the accuracy of those thermometers independently.

## Prediction

No later replacement query was needed. The original event files supplied the 2024 and 2026 dense tests.

## Decision

Keep the corrected research reader and preserve the earlier publication history.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-lineage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-lineage-20261229.json)
