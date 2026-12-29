# Can a forecast of downstream warming distinguish redirected and gradual release changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-outlet-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Removing the estimated air response at the outlet did not recover the correct downstream behavior.

## Question

In 2023 relaxing toward a downstream control temperature worsened average Sacramento errors. In the Feather the inferred cold-branch gain caused extra alarms. Can each station distinguish gradual equilibration from a persistent release change?

## Method

Compare the selected memory response with three ways of transferring an outlet signal to the next stations. Forecast KWK from recent stable water instead of applying a permanent target, project mixed FTA separately, then pass on changes in air-driven heat gain relative to each upstream reference. Repeat by coupling the regulated outlet change half as strongly. Test a control which uses the slope of the previous seven water days only when the issued future air reinforces the trend. All candidates use issue-only data. The coupled pathways adjust gradients and never add discharge.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

Transferring the full outlet correction gave 0.752°C RMSE and half the correction gave 0.734. Carrying a recent trend only when the forecast reinforced it gave 0.733. The previous forecast scored 0.678.

All three worsened final-day RMSE. The trend alternative reduced warm misses from 325 to 234 but increased false alarms from 208 to 315.

## Physics

A stable release assumption misses changes in the source. A coincident air trend is insufficient to identify release timing.

## Prediction

No proposed treatment improved both continuous temperatures and sustained events.

## Decision

Reject these outlet adjustments. Seek independent operating information.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-outlet-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-outlet-20261229.json)
