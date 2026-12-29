# Does low-flow arrival spread help on unfamiliar winters?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-short-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

Spreading low-flow arrival improved on the previous six-hour release rule in all three winters. In the quiet winter it lost to holding.

## Question

Will the unchanged transfer of only low-flow changes from three to three through six hours keep its short-lead advantage?

## Method

Run the exact preceding algorithm and all its controls on unseen winter intervals. Compare per season on all previously required sources plus a minimal matched view requiring just THA, the low-flow branch and local discharge. Keep a separately labelled 2022 summer comparison. Use the original event, paired weekly bootstrap, one-week deletion and stale-site checks.

## Measured

Repeat the original common-panel 1–6 hour comparison against holding and three-hour travel with lower RMSE and MAE than each. Require 80% of possible observations, at least 20 change pairs in three distinct weeks, no more misses or false calls than the three-hour control, and no reversal under deleting one full week. Report the zero false calls from holding and retain the earlier no-promotion constraints. For the new clock and cutoff tests, a tie, unsupported case or adverse season cannot justify a general win. Check 12 hours and day 14 separately.

## Results

At a one-hour cutoff winter RMSE fell from 1.504 to 1.488, 2.039 to 2.026 and 6.924 to 6.644 m³/s. The 2024 calculation retained 239 changes while reducing false calls from 55 to 47.

With two hours withheld the 2024 result was 8.391 to 8.138 m³/s. The change on omitting each individual week remained favorable. Winter 2022 had only two weeks of changes and winter 2023 had none. Holding then scored 0.609 m³/s.

## Physics

The low path's longer transit is plausible in winter. A stationary river supplies little evidence about transfer of a change.

## Prediction

Improvement relative to the previous physical rule transferred. Accuracy relative to holding and support for change detection fell short in separate periods.

## Decision

Retain the fixed spread for further testing only. No broad improvement claim or operational switch.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-short-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-short-20261229.json)
