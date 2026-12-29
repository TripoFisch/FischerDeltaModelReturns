# Can incoming heat estimates reduce missed warm periods below Thermalito?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-alerts-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

A fading local error avoids 26 definite missed warm weeks in 2024 and 15 in 2026, while the overall temperature forecast worsens.

## Question

Do mean corrections narrow the weekly high-temperature deficit without flagging too many cool weeks?

## Method

Keep the earlier seven-day median heating estimate unchanged and replace only the forecast mean. Compare the 68°F adult screen below Thermalito over 22 spring starts, days 7–14. Reapply shared-date bounds to unknowns, remove the highest daily sample, shift readings ±0.3°C and compare the prior hourly forecast, last week's high average and prior median heating baseline.

## Measured

Require no increase in either missed warms or false alarms for any unresolved outcomes relative to the median heating reference in both later years. Preserve adverse changes and count unique dates. This is a water-temperature screen, without a fish response model.

## Results

Keeping peak treatment unchanged reduces confirmed lower Feather misses from 70 to 44 and from 60 to 45. Each year has 176 overlapping predictions, with every week fully after the start.

No unresolved outcome assignment increases false calls against the previous median heating estimate. Dropping the highest daily sample preserves the result. A uniform downward thermometer adjustment of 0.3°C removes that guarantee.

## Physics

A small correction can cross a fixed threshold even if larger temperature errors increase elsewhere. Neither outcome establishes animal stress.

## Prediction

The warning gain fails the broader temperature requirement. It remains sensitive to instrument bias.

## Decision

Retain the threshold evidence for research without changing alerts.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-alerts-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-alerts-20261229.json)
