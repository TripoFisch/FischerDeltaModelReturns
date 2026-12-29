# Does spreading storm timing improve a long-range rainfall forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-forcing-20261229.html) · Tributary routing · 2026-12-29 · completed

Spreading the forecast storm helped a soil reservoir during development, but the remaining errors were large.

## Question

The winter hindsight comparison favored a better storm sequence over merely fixing the total. Can we test timing uncertainty without using later weather?

## Method

Test symmetric arrival-time diffusion increasing with lead while conserving each issue’s precipitation supply. Try a fixed 24-hour spread, a narrower variable spread and the equal mixture of minus-one-day and plus-one-day storm positions. Apply the older linear and soil-store rules. Contrast an independent cool-upland partition and a nonnegative mixture of near-term discharge with new rainfall attribution. Flood discharges attenuate toward base as a separate wet-weather alternative. All predictors use archived issue rain and measured history only. Prior development issues from Jan 3 through Feb 21, 2023 every 7 days and November 11, 14, 16, 18, 19, 20, 22, 25 of 2024. Supplemental 12 UTC issues December 5 and 19, 2023 plus January 16, January 30, February 6 and February 20, 2024. Rain comparisons only on Jan 3, Jan 10, Feb 21 and Nov 11, 18, 22 in the earlier campaigns, December 5, January 30 and February 20 in the supplemental set. All eight-plus-eight-plus-six issue lists remain fixed. Use 2018–22 historical rates only for fitting. The older upstream periods inform interpretation and choices. No 2025 or protected windows.

## Measured

Compare joint daily gauge support at Bend, Colusa and Wilkins if observations allow, elapsed days one through fourteen and separately days 1–9 against the deterministic forecast. Retain the raw hold, preceding daily hold, native NOAA HEFS mean and median, and same-input physical control. Require lower all-day and week-two MAE and RMSE, no increase in day-14 RMSE or 90th-percentile absolute error and no site RMSE over 5% worse. Keep the named rating, physical and date limitations visible. No promotion on exploratory evidence.

## Results

On the three November weather cases, increasing the timing spread cut soil response RMSE from 257.0 to 256.3 m³/s. In the earlier winter the corresponding change was 254.1 to 238.6.

The two complete supplemental storms gave 389.34 with the spread and reservoir, compared with 454.16 for the simple linear rule, 392.25 for holding and 159.05 for NOAA’s mean.

## Physics

Spreading the pulse cannot recover missing rain or a release change.

## Prediction

The local gain falls short of matched provider forecasts and downstream safeguards.

## Decision

Retain the weather comparison as a control. No operational change.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-forcing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-forcing-20261229.json)
