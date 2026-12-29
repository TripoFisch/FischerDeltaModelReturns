# What observations can test temperatures above the Afterbay return?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-archive-20261229.html) · Robinson Riffle and hatchery releases · 2026-12-29 · completed

All 192 later launches had initial temperature, measured branch flow and 14 days of archived air forecasts.

## Question

Can the upper branch support a 14-day comparison without using the later release?

## Method

Read only the frozen July–November hourly archive for the fish barrier, hatchery and riffle. Align fixed standard-time day ends at 08 UTC. Check units, gaps, flags and availability of the three daily GEFS air samples. Require 18 of 24 valid hours for a daily average. For daily-level comparisons require the last reading among the final three hours. Retain unsupported starts in coverage counts.

## Measured

Reproduce the previous two persistence controls to within 10⁻⁹°C on the earlier four disjoint 14-day windows before comparing to previous analogues. Check every forecast's cutoff, including the last hourly observation.

## Results

Each later year contained 1,344 daily comparisons covering 109 separate target dates. Requiring all hourly readings for heat events left 1,316 and 1,274 opportunities respectively.

The two earlier controls on four disjoint windows agreed within 10⁻⁹°C for daily, week-two and final-day errors. Removing every water record later than each start reproduced all histories.

## Physics

The time and location checks establish what is observable at the riffle, upstream of the Afterbay return.

## Prediction

These data support historical comparison. Timestamp checks cannot establish live arrival times.

## Decision

Keep the matched archive and last-reading controls.

## Limitations

Historical research on Robinson Riffle, upstream of the Thermalito Afterbay return. Fit on 2023 alone. Keep all 96 daily starts from August 3 to November 6 inclusive in 2024 and 2026 after freezing the methods. The four 14-day windows through September 28 were previously reviewed. Later dates were available in source archives and have appeared in other lower Feather studies. No 2025, held-out reserve or future water inputs. Preserve the original model and public products.

Validation here concerns a single thermometer and historical launches. Water delivery time and actual hatchery operations are unknown. The forecast and warning checks were set before opening these transfer scores.

## Reproduction

Use python -B verify_final.py public for checksums. See reproduce.md for the 2023 fit, input seals and frozen later transfers.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-reach-archive-20261229.json)
