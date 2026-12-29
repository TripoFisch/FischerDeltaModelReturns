# Do entering releases and later level changes move together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-signals-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

The sharp disagreement in released water during winter 2023 arose without an abrupt downstream level change.

## Question

Can winter spill changes, local outliers or a wrong release component explain a gain or a loss?

## Method

Compare lagged changes and 10% disagreements on simultaneous stage and flow. Keep missing samples, timing skew, first hours after outages, high discharge and local stage reversals visible. Use fixed alternatives with and without the 2026 discrepancy rule only as a diagnostic. Preserve the underlying raw measurements in all primary tables.

## Measured

Do not assign a sensor fault or remove a changed value from scores because it disagrees with a fitted path. Require independent measurements for an attribution.

## Results

There were 23 matched winter hours with a release disagreement above 10% in 2023. The earlier six-hour flat-signal flag caught 16. Neither the other winters nor the summer interval showed the same sustained zero-total behavior.

On the 23 affected hours a three-hour transfer of the reported total scored 27.49 m³/s versus 3.45 for the outlet sum. Stage and computed discharge never moved in opposite directions on 1,282 supported hourly changes.

## Physics

Agreement between reported stage and computed discharge is expected from a rating. It does not independently verify the station.

## Prediction

The release conflict can create false changes in an otherwise quiet downstream record.

## Decision

Keep all observed targets and pursue explicit source-conflict handling.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-signals-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-signals-20261229.json)
