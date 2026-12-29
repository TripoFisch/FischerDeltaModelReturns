# Can a wetness-dependent correction survive downstream?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-coupling-20261229.html) · Tributary routing · 2026-12-29 · completed

Restricting corrections to agreement between two runoff estimates helped twice in development and failed in transfer.

## Question

The physical soil-store forecast transferred to the lower gauges better than the linear response in winter. Can a correction depending on wetness or forecast disagreement make that improvement portable?

## Method

Compare two high-flow alternatives to the previous stage correction using the same local storm total. First transfer the difference between locally routed terrain-basin soil response and the NOAA Bend route, attenuated by relative downstream flow. Then apply only the smaller correction when linear and reservoir forecasts agree on direction. Finally use an independent rain-to-water blend in which the elevated soil response replaces the linear rule according to the historical rank of antecedent branch flows. Select before testing any new dates. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Compare joint daily gauge support at Bend, Colusa and Wilkins if observations allow, elapsed days one through fourteen and separately days 1–9 against the deterministic forecast. Retain the raw hold, preceding daily hold, native NOAA HEFS mean and median, and same-input physical control. Require lower all-day and week-two MAE and RMSE, no increase in day-14 RMSE or 90th-percentile absolute error and no site RMSE over 5% worse. Keep the named rating, physical and date limitations visible. No promotion on exploratory evidence.

## Results

The agreement rule scored 260.31 m³/s against 265.0 in November and 203.38 against 206.9 in the earlier winter.

On supplemental storms it scored 168.33 against 159.05. The soil-based staged alternative gave 169.26. Restoring older history yielded 141.67 against 134.10 over 120 pairs.

## Physics

Agreement is weak evidence when both responses use the same weather and omit the same changing release.

## Prediction

The added corrections failed in both supplemental comparisons.

## Decision

Reject the correction. Separate release variability and local inflow errors.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-coupling-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-coupling-20261229.json)
