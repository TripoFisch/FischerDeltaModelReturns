# Does incomplete mixing just below the Thermalito outlet matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-lateral-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

The better direction for a possible bank-temperature correction reversed between years.

## Question

The aerial view shows a side outlet and a divided reach near FTA. If FTA lies closer to one incoming branch, does its temperature overstate or understate the change farther down the river?

## Method

Keep the 2023 branch_blend and the raw fortnight forecasts. At FOW and Gridley only test a correction to the change in the FTA minus FRA temperature contrast. Weight by the hypothetical fraction of 600 cubic feet per second in the measured total. Compare enriching the low-flow contribution, half that change, and reversing its sign. Delay and attenuate the correction downstream. Leave FTA and branch temperatures unchanged. Compare all three alternatives on the original hourly and daily point support with no extra water. Select the lowest downstream RMSE in 2023 before opening the new FRA record.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

The development choice reversed the sign of the low-flow correction. On FOW and Gridley it improved the 2024 blend from 0.807 to 0.779°C RMSE, while the opposite and half changes gave 0.838 and 0.822.

In 2026 the same selection worsened 0.780 to 0.813. The opposite and half adjustments gave 0.755 and 0.767. These are secondary comparisons after selection.

## Physics

The aerial view motivates testing incomplete mixing, without establishing the temperature on either side of a cross section.

## Prediction

A fixed orientation of the bank correction is inconsistent with the transfer.

## Decision

Reject a fixed bank adjustment. Seek paired cross-channel temperatures or an independent measure of the branch split.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-lateral-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-lateral-20261229.json)
