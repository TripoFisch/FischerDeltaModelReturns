# Can a travel-and-storage rule carry over to new river episodes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-transfer-20261229.html) · Tributary routing · 2026-12-29 · completed

No candidate passed the locked cross-gauge and two-week comparison.

## Question

Can any upstream rainfall or routing choice survive a locked new exposure on three mainstem stations?

## Method

Use the earlier rain-only baseline, issued HEFS mean and median, deterministic common days, raw hold and previous-day control. Freeze source, candidate formulas and primary comparisons after development but before retrieving December 2023 and Jan–Feb 2024. Keep repeats of old dates as development only. Test all primary quantities after masking any later observations and retain a 5% measurement sensitivity. Check storm occurrence and peak timing by site in addition to pooled metrics. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Compare joint daily gauge support at Bend, Colusa and Wilkins if observations allow, elapsed days one through fourteen and separately days 1–9 against the deterministic forecast. Retain the raw hold, preceding daily hold, native NOAA HEFS mean and median, and same-input physical control. Require lower all-day and week-two MAE and RMSE, no increase in day-14 RMSE or 90th-percentile absolute error and no site RMSE over 5% worse. Keep the named rating, physical and date limitations visible. No promotion on exploratory evidence.

## Results

Only January 30 and February 20 had complete required histories. On 84 matched days, holding gave 392.25 m³/s, the independent forecast 280.03, provider-driven routing 168.52 and agreement correction 168.33. The NOAA mean scored 159.05 and median 161.93.

Across the first nine days the NOAA deterministic forecast scored 198.04 and our shared-source winter route 183.67. The route lost in week two to the provider mean by 123.05 to 95.65. The independent method caught 63 of 81 high-flow days. NOAA’s mean caught all 81.

## Physics

The two fully supported cases give a severe high-water test and limited evidence for general flow regimes.

## Prediction

Short leads and a single last day gave isolated gains. The full-period tests, site safeguards and measurement sensitivities give no basis for promotion.

## Decision

Keep production unchanged. Report recovered history and investigate a release schedule with archived issue times.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-transfer-20261229.json)
