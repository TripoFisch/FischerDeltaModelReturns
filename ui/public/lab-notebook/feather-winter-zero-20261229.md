# What happens when the total goes to zero but its outlets keep flowing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-zero-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

A reported zero total conflicted with both positive paths for 23 consecutive winter hours.

## Question

Is an impossible total consistent with a real controlled release or an archive conflict?

## Method

After seeing 23 consecutive zero totals in the new 2023 winter, preserve the raw readings and separately test the confirmed beginning, end and flags against contemporaneous outlet reports and observations three hours later. Distinguish a true zero at every outlet, a stale positive release, a genuinely dry outlet, a missing input and an upstream delay using controlled synthetic cases.

## Measured

Never mark a real zero as missing automatically. Different branch arrival times and related instrumentation preclude a definitive source diagnosis.

## Results

At 20 UTC March 1, 2023 the total became zero and remained there through 18 UTC March 2 with no status flag. The combined branches ranged from 1,078 to 1,092 cfs and measured downstream flow from 825 to 993.

The zero-conflict test preserved a synthetic all-path shutdown. But delayed reports at both outlets falsely suggested 3 more hours of flow, and a shared stale feed also broke the rule.

## Physics

A zero total with positive releases merits investigation. Timing, shared telemetry and a genuine shutdown cannot be separated by a sign test alone.

## Prediction

The numerical counterexample survives despite the historical mismatch. No observation was replaced.

## Decision

Retain the original total and issue a research flag only.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-zero-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-zero-20261229.json)
