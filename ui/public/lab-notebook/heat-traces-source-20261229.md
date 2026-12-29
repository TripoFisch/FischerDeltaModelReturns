# Can a shared upstream heat error be isolated from independent gauge noise?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-source-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

Treating nearby thermometer errors as one continuing heat source worsens both seasons.

## Question

Do matching errors below a regulated source reveal missed heating already carried by the incoming water?

## Method

Treat the main Sacramento sequence and the three thermometers below Thermalito as separate source chains. Keep the low-flow riffle separate. Estimate one robust common temperature error per reach from earlier starts only. Compare all gauges with a leave-target-out estimate, a robust sign-consensus option and one-day downstream delay. Test unit and reference-direction behavior independently.

## Measured

Keep only research candidates that reduce equal-station root mean square daily error for both the full fortnight and day 14 in 2024 and 2026, improve more than half the thermometers, and avoid any station regression larger than 5% on the full fortnight. Require warm misses and false positives not to rise at the lower Feather after accounting for unknown outcomes. Compare every alternative against the same prior forecast and persistence. Do not promote on these already studied dates.

## Results

Adding a common signal raises daily error from 0.662 to 0.704°C in 2024 and from 0.623 to 0.685°C in 2026.

Excluding the target gives 0.708 and 0.687°C. Requiring sign agreement gives 0.698 and 0.683°C. Adding a day of downstream travel does not rescue the common signal.

## Physics

An apparent shared departure can reflect weather, repeated calibration or a pulse already observed. A spatially shared residual cannot establish ongoing heat input.

## Prediction

Each broad common-source variant fails both challenge years.

## Decision

Reject a shared correction inferred directly from recent errors.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-source-20261229.json)
