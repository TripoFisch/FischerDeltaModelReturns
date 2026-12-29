# Can a wet lower catchment supply what the single-channel calculation misses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-lateral-20261229.html) · Tributary routing · 2026-12-29 · completed

Accounting for reduced transfer at high flows produced the largest local gain.

## Question

The daily routed response is too weak at Colusa in January, and the simple high-flow fit found no spill effect upstream of Colusa. Can wet-season tributaries and overflow be separated in the historical flow relationship?

## Method

Use only pre-2023 December–March daily sequences to fit the flow response downstream. Preserve travel weights. Compare winter-only offsets with a positive inflow gain and an increasing, flattening two-slope relationship including a constrained high-flow loss. Keep implied lateral and diverted water in the ledger. Test the same response on both incoming NOAA guidance and the three-site local runoff estimate. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Compare joint daily gauge support at Bend, Colusa and Wilkins if observations allow, elapsed days one through fourteen and separately days 1–9 against the deterministic forecast. Retain the raw hold, preceding daily hold, native NOAA HEFS mean and median, and same-input physical control. Require lower all-day and week-two MAE and RMSE, no increase in day-14 RMSE or 90th-percentile absolute error and no site RMSE over 5% worse. Keep the named rating, physical and date limitations visible. No promotion on exploratory evidence.

## Results

The historical winter fit assigned Colusa a response of 1.8 below 649 m³/s and 0.33 above. At Wilkins the slope fell from 1.05 to 0.27 above 558. Each fit used more than 600 paired days.

The independent rain and soil trial improved from 389.34 to 280.03 m³/s RMSE. With supplied Bend flow it improved from 233.8 to 168.52. The six-issue recovered-history check still trailed the provider by 143.46 to 129.95.

## Physics

The fit can combine tributaries, overbank flow and storage. It does not identify the fractions of water entering each branch.

## Prediction

The stronger downstream behavior falls short of the issued benchmark and late-horizon guard.

## Decision

Keep this seasonal response as an experimental comparison. No operating change.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-lateral-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-lateral-20261229.json)
