# Can a side branch keep the floodplain from returning false flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-overflow-20261229.html) · Tributary routing · 2026-12-29 · completed

Limiting the main channel response helped, but spill estimates missed substantial amounts of water.

## Question

What happens to forecast peaks when water can leave the mainstem before Colusa and Wilkins?

## Method

Use the historical dependent-station flow distribution to fit a nonnegative segmented response to incoming discharge. Compare free through-flow with a soft cap and a conservative bypass split with one-day and three-day temporary storage alternatives. Credit measured weir discharges only in diagnostics after scoring. Report projected diverted and returned volumes and never treat missing weir observations as closures. Evaluate direct Bend forcing and locally calculated forcing separately. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Compare joint daily gauge support at Bend, Colusa and Wilkins if observations allow, elapsed days one through fourteen and separately days 1–9 against the deterministic forecast. Retain the raw hold, preceding daily hold, native NOAA HEFS mean and median, and same-input physical control. Require lower all-day and week-two MAE and RMSE, no increase in day-14 RMSE or 90th-percentile absolute error and no site RMSE over 5% worse. Keep the named rating, physical and date limitations visible. No promotion on exploratory evidence.

## Results

The simple upstream route gave 233.8 m³/s RMSE. The soft cap gave 219.9, a bypass gave 220.7 and local storage gave 220.6 on the two complete supplemental events.

Where weir flow was reported, the Colusa estimate was 156 m³/s low on average over 21 days. Tisdale was 76 low over 26 days. Missing readings give no evidence about dry-day false alarms.

## Physics

Several storage assumptions reduce the same error. The reported spill volumes do not support a unique water balance.

## Prediction

All three alternatives still trailed NOAA’s 159.05.

## Decision

Keep spill as an unresolved pathway. Do not assign a fixed diversion rule.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-overflow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-overflow-20261229.json)
