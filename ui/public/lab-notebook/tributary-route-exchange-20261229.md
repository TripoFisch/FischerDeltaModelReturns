# Can independent timing information improve downstream NOAA estimates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-exchange-20261229.html) · Tributary routing · 2026-12-29 · completed

Combining the rain response and provider forecast produced inconsistent improvements.

## Question

Is the upstream storm departure from forecast informative about the next channel beyond what NOAA already captured?

## Method

Compare additive transfer of a causal initial mismatch, a 50% correction by the difference between local and upstream-routed NOAA predictions, and a stage-dependent correction that fades when high flow suggests bypassing. Also test a fixed blend with an independent water-balance estimate. Report shared-source performance separately from rainfall-only cases. No gauge after nominal cutoff, forecast-only transport after launch. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Compare joint daily gauge support at Bend, Colusa and Wilkins if observations allow, elapsed days one through fourteen and separately days 1–9 against the deterministic forecast. Retain the raw hold, preceding daily hold, native NOAA HEFS mean and median, and same-input physical control. Require lower all-day and week-two MAE and RMSE, no increase in day-14 RMSE or 90th-percentile absolute error and no site RMSE over 5% worse. Keep the named rating, physical and date limitations visible. No promotion on exploratory evidence.

## Results

The partial correction scored 256.53 m³/s against the provider mean of 265.0 in November, then 212.62 against 206.9 in the earlier winter.

On the two complete supplemental issues the staged correction gave 172.03 against 159.05. The isolated day 14 comparison of 95.61 against 108.91 covers only six gauge days.

## Physics

These estimates share upstream guidance. A useful correction has to add information beyond the issued product.

## Prediction

The isolated late gain did not carry across the full period.

## Decision

Reject the fixed correction and assess whether agreement between local model types helps.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-exchange-20261229.json)
