# How much uncertainty remains after river and reservoir mixing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-routing-20261229.html) · Feather intake operating uncertainty · 2026-12-29 · completed

Day-14 forecasts at the lower stations beat holding the mean in all five autumns, but the calendar step often did better.

## Question

Do blended choices improve three stations below the Afterbay?

## Method

Propagate the ensemble and each control with the earlier fixed low-flow and mixed-storage kernels. Use the same measured initial conditions and coverage rules. Assess FTA, FOW and Gridley individually. Compare disjoint 14-day windows separately. Keep the unchanged forecast whenever the flow checks fail.

## Measured

Primary ensemble takes equal weight over one-degree Fahrenheit offsets from −4 through +4 and one-, three- and seven-day ramps ending on the specified date. Bound the change by the signed scheduled increment and the gap to the offset goal. No tuning or choosing a better mixture. Compare against repeating the previous daily mean, the simple calendar change and the bounded three-day change. Require lower root mean square errors on both all days and day 14, at ORF and FRA in both earlier autumns, ≥80% physical support and no extra six-hour missed or false warnings against persistence. Test transfer separately on all three later spring and fall seasons. No added error above 0.05°C at any lower site, and gains over the original calendar routing and persistence at day 14 in every autumn. Remain in research in all cases.

## Results

Averaging the three lower stations equally reduced autumn day-14 error from 1.611 to 1.604°C in 2021 and 1.674 to 1.662°C in 2022. The full scheduled step through both paths gave 1.588 and 1.659°C respectively.

The ensemble day-14 error was 1.525, 1.224 and 1.259°C in 2023, 2024 and 2026. The calendar step through both paths gave 1.420, 1.166 and 1.290°C.

## Physics

A smoother inlet change need not yield a more accurate mixed outlet response.

## Prediction

The two-path forecast missed the required comparison with the abrupt change.

## Decision

Keep inlet and branch choices separate in testing.

## Limitations

Register before seeing the earlier ORF data. Historical stress tests use only the existing locally preserved records and the 20 earlier queries from the previous transfer. No new source queries, withheld 2025 measurements, model edits or issued water-temperature competitor. August through early November 2021 and 2022 at the hatchery test an unseen temperature series. Some lower-river data, the 2023, 2024 and 2026 summers and spring had already been examined. Use the 2006 planning objectives as hypotheses. Actual valve operations, reservoir temperature profiles and obligations for these specific days are not known.

The temperature objectives and historical storage reference are hypotheses. We cannot identify actual operations, cold-pool depth or fish outcomes from the water-temperature gauges.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to apply the same 27 scenarios to the preserved records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-routing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-control-routing-20261229.json)
