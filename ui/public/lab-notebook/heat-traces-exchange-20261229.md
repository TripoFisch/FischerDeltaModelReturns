# Can two physical heat sources be estimated from the forecast errors along a river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-exchange-20261229.html) · Forecast heat pathways · 2026-12-29 · completed

Separating incoming heat from downstream exchange produces a small 2024 gain and a 2026 loss.

## Question

Can simultaneous upstream and downstream errors identify incoming release heat and heat gained along the channel?

## Method

Represent a head temperature error attenuating downstream and an atmospheric contribution increasing along the reach. Fit the two amplitudes to earlier errors only with fixed weak regularization and robust clipping. Compare immediate and delayed propagation, short and long decay and a sign-consistent source-only alternative. Keep situations without usable adjacent thermometer evidence unchanged. Test idealized head-only and atmosphere-only inputs.

## Measured

Retain physical interpretation only if the distinct source patterns survive changes of lag and removal of the target sensor. Do not claim identified fluxes without independently measured release temperature. Require broad accuracy and warning checks before retaining any rule.

## Results

A short-lived two-source adjustment lowers daily error from 0.66169 to 0.65997°C in 2024 but changes day 14 from 0.73303 to 0.73312°C.

In 2026 the same adjustment raises daily error from 0.62264 to 0.62528°C and day 14 from 0.73993 to 0.74080°C. Omitting the target gauge, changing propagation or holding the error longer does not pass.

## Physics

A pair of ideal heat signatures was recoverable in a synthetic test. The observed chain lacks measured residence time or separate heat fluxes to identify them in real water.

## Prediction

The two-source estimate fails the annual, final-day and station breadth requirements.

## Decision

Reject the residual-based heat inversion as a forecasting change.

## Limitations

The nine Sacramento and Feather thermometers, 39 launch days in each of 2023, 2024 and 2026 and earlier spring threshold outcomes are known development data. No protected or new dates. Only the correction can be evaluated for reporting delays. The archived Sturgeon mean temperature forecast may use the latest gauge sample. Use original fixed standard time with 08 UTC day boundaries. This is a historical research comparison. No claims about issued performance, independent replication or fish survival.

The correction sees earlier prediction errors under a stated reporting delay. It uses archived predictions whose publication-time limitations still apply. Adjacent launches and weekly thermal outcomes overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat-traces-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat-traces-exchange-20261229.json)
