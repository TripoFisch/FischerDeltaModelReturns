# Do recent short-range temperature misses persist?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-local-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

Correcting for recent local misses does not consistently improve the next fortnight.

## Question

Can a station retain the direction of earlier errors after Sturgeon restarts from a measured temperature?

## Method

Compare robust local one-day error, robust errors up to a week old, a decaying influence and a slowly charging tendency from repeated prior misses. Avoid weighting a date more heavily when several earlier starts predict it. Use fixed clipping and damped thermal memory in both directions.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

Adding the earlier one-day error improves the 2024 full-horizon score from 0.662 to 0.659°C across nine stations, with six improving. The 2026 score rises from 0.623 to 0.676°C.

Pooling older misses raises the 2024 and 2026 errors to 0.756 and 0.748°C. Decaying the correction gives 0.677 and 0.657°C. The continuing tendency is also worse.

## Physics

An observation used to initialize the river may already contain the heat that was previously missed. A local addition risks counting it twice.

## Prediction

No local addition passes the cross-year daily and day-14 requirements.

## Decision

Reject the local temperature changes. Keep the separate threshold result available for follow-up.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-local-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-local-20261229.json)
