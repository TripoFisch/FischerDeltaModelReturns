# Which heat correction would an earlier season have selected?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-choice-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

The 2023 screen selects the previous model ahead of all 24 corrections.

## Question

Does a method chosen on 2023 preserve gains when applied to 2024 and 2026 without changing any settings?

## Method

Freeze all algorithms and parameters before opening the later corrected results. Select one correction on 2023 using the equally weighted full-horizon and day-14 station error ratios to the baseline, preserving a no-change option and full alternatives. Report the 2024 and 2026 comparisons separately, including misses on known warm dates.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

The best alternative's combined ratio is 1.0033 against 1.0000 for no change. The unchanged model also wins with zero and two additional reporting days on the correction.

No alternative meets the joint daily error requirements across 2024 and 2026. Five corrections meet the original warm alert requirements alone.

## Physics

A water temperature error shared across forecasts does not show that a persistent heat flux is missing.

## Prediction

The earlier model remains ahead of holding the latest daily average across both later years. None of the new choices is robust enough to displace it.

## Decision

Retain the prior forecast for these comparisons and hold the later dates as development evidence.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-choice-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-choice-20261229.json)
