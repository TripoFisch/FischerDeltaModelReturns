# Can independent rain and routed flow improve three stations at once?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-channel-20261229.html) · Tributary routing · 2026-12-29 · completed

A speed that changed with discharge did worse than the average travel rule.

## Question

What share of the Bend Bridge gain survives through the 187-km reach to Colusa and the next 40 km to Wilkins?

## Method

Compare a fixed hydraulic lag derived from map length and a nominal 1.2 m/s wave speed, a historical nonnegative lag fit and a flow-dependent pulse speed scaling as discharge to the two-fifths power. Propagate prior water already en route. Fit station offsets and attenuation only from pre-2023 data. Apply the same transfers to the held Bend reading, locally predicted Bend forecasts and the directly issued NOAA Bend series. These are separate input families. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Compare joint daily gauge support at Bend, Colusa and Wilkins if observations allow, elapsed days one through fourteen and separately days 1–9 against the deterministic forecast. Retain the raw hold, preceding daily hold, native NOAA HEFS mean and median, and same-input physical control. Require lower all-day and week-two MAE and RMSE, no increase in day-14 RMSE or 90th-percentile absolute error and no site RMSE over 5% worse. Keep the named rating, physical and date limitations visible. No promotion on exploratory evidence.

## Results

The historical average delays were 33.2 and 11.5 hours on consecutive reaches. With NOAA supplying Bend, those delays gave 233.8 m³/s RMSE over the two complete supplemental storms.

The variable-speed version gave 248.9. Direct NOAA predictions across all three points gave 159.05.

## Physics

Speeds alone do not account for side channels, weir overflow, storage or changes in local runoff.

## Prediction

The modified delay made the pooled loss larger.

## Decision

Reject this change. Test the transfer of volume as well as timing.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-channel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-channel-20261229.json)
