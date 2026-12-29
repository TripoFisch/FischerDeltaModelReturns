# Which Feather and Sacramento stations actually measure between hours?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-inventory-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

Four Feather River stations yielded usable quarter-hour water temperatures. None of the five Sacramento stations had comparable event support here.

## Question

Do archived event-mode temperature series exist at enough gauges to check the missing highs directly?

## Method

Use the signed CDEC station descriptions to select water-temperature instruments with event support. Reuse Robinson Riffle's earlier records. Request only KWK, BND, FTA, FOW and GRL separately for May 12 through August 2 in 2023, 2024 and 2026. Preserve the exact query, receipt, units, timestamps, rows, duplicates, flags, cadence and sentinel values. Fail closed on rate limits or inconsistent identity. No more than 15 public requests.

## Measured

Preserve the complete hourly comparison. Require unambiguous station, units, sample time and cross-feed agreement before treating a coincident event reading as direct support. No substitutions at unmeasured times. Report all lost sites, excluded cases, timing alternatives and shared outages. No operational change or scoring claim against an independently issued competitor.

## Results

Of five new 2023 requests, three yielded event histories already represented in earlier study files. Two were empty. The event records ended in 2016 at Keswick and 2008 at Bend.

At Robinson Riffle, both hourly and event-mode files were already archived. At the other three Feather stations the original archive used event measurements directly, so we stopped after five requests.

## Physics

The presence of a temperature instrument in a catalog does not guarantee that it measured every quarter hour in a given year.

## Prediction

Dense comparisons are possible at only a subset of the original nine sites.

## Decision

Retain exact source periods and restrict dense results to the supported Feather gauges.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-inventory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-inventory-20261229.json)
