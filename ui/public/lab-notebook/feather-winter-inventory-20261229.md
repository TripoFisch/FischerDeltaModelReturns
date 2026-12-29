# When can both Feather River paths be tested historically?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-inventory-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

The exact split can first be tested after August 2021. The earlier summers lack two essential public sensors.

## Question

How far back can we measure simultaneous low-channel, Afterbay and downstream discharge?

## Method

Check outlet catalogue dates and metadata hashes before any archive queries. Save a new query list, require matching IDs, durations, exact units and observation times, count nulls and repeated timestamps and preserve partial coverage. Respect CDEC stop signals and never infer a missing outlet from measured downstream water.

## Measured

Only score physical variables on the intended instrumentation. No reshuffling dates, interpolation, substitutions or changing CDEC clocks after outcomes. Keep the earlier unsupported dates documented.

## Results

The fish barrier and Afterbay hourly records start August 27, 2021. The hatchery discharge begins December 26, 2019. None permits an exact 2018–20 summer reconstruction of all branches.

All 24 registered public archive requests succeeded. Winter 2023 had 1,512 hours of branch data but only 1,454 downstream discharge hours. Other missing records stayed missing.

## Physics

A total alone cannot identify how much water arrives by each physical path.

## Prediction

The newer windows have adequate hourly coverage for testing, with fewer independent release changes than overlapping predictions.

## Decision

Retain the early coverage gap and preserve the full timestamps, source families and quality counts.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-inventory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-inventory-20261229.json)
