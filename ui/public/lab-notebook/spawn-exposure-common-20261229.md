# Does a coherent correction to weather and regulation help both rivers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-common-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Weather and release corrections together lost final-day skill in 2026.

## Question

Can a local atmospheric adjustment and revised release dynamics work together without sacrificing station reliability?

## Method

On the same three non-overlapping issues per year used by localair, compare the best pure weather choice from 2023 with its combination with the selected Sacramento control and Feather branch methods. Compare updating only weather, only release response, and both. Retain previous controls and make the small number of independent events explicit. Freeze all choices on 2023.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

On the matched weather subset, adding local air to the release response lowered 2024 RMSE from 0.854 to 0.838°C and 2026 RMSE from 0.698 to 0.696.

Day fourteen in 2026 worsened from 0.881 to 1.007, while local weather alone scored 0.834. The alternative local changes, half weight and reach average gave 0.907, 0.892 and 0.903 when combined with release response.

## Physics

Air heating and controlled releases interact. Improved individual components need not combine well.

## Prediction

The late-horizon loss fails the predefined requirement.

## Decision

Reject the combined update and test independent local weather dates.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-common-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-common-20261229.json)
