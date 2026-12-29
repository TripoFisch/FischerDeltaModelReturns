# Do gains survive changing river, month or forecast lead?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-transfer-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

The most competitive correction loses its benefit in 2026 even after removing any single thermometer.

## Question

Is a better pooled result driven by just one date or thermometer?

## Method

Report all gauges and equal-station comparisons at days 1, 7 and 14, days 8–14 and the whole fortnight. Compare 2024 and 2026 separately. Delete each gauge, leave out successive seven-day launch blocks, give each target date equal weight and inspect day-14 coverage. Report distinct launch and outcome counts.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

The shorter two-source correction beats the 2024 full-period error on all nine station omissions and all seven launch-block omissions. Equal-date error improves from 0.645 to 0.643°C.

In 2026 no station omission and only one of seven block omissions improves. Equal-date error rises from 0.649 to 0.652°C. The prior forecast scores 0.740°C on day 14 against 1.025°C for the latest reading.

## Physics

The season-to-season reversal survives matched coverage and station deletion. A single unreliable gauge is insufficient to explain it.

## Prediction

The intended transfer across years fails despite a broad gain in the first comparison.

## Decision

Do not promote from a single season. Keep earlier checks and all adverse results.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-transfer-20261229.json)
