# Do uncertain controls help to identify long warm periods?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-heat-20261229.html) · Feather intake operating uncertainty · 2026-12-29 · completed

The average forecast traded false warnings for missed events.

## Question

Can the scenarios distinguish hot days at the riffle without generating extra false warnings?

## Method

Propagate all 27 thermal scenarios and hold the previous hourly cycle about each daily forecast. Compare complete observed days with at least six hours above 17.5°C. Compare the majority scenario vote, any scenario, unanimous vote and the ensemble mean, and compute probability error. Repeat with ±0.3°C readings. Report counts of observed dates. Treat scenario fractions as sensitivities, not calibrated probabilities.

## Measured

Primary ensemble takes equal weight over one-degree Fahrenheit offsets from −4 through +4 and one-, three- and seven-day ramps ending on the specified date. Bound the change by the signed scheduled increment and the gap to the offset goal. No tuning or choosing a better mixture. Compare against repeating the previous daily mean, the simple calendar change and the bounded three-day change. Require lower root mean square errors on both all days and day 14, at ORF and FRA in both earlier autumns, ≥80% physical support and no extra six-hour missed or false warnings against persistence. Test transfer separately on all three later spring and fall seasons. No added error above 0.05°C at any lower site, and gains over the original calendar routing and persistence at day 14 in every autumn. Remain in research in all cases.

## Results

In autumn 2022, 287 positive forecast opportunities represented 27 dates. The ensemble mean missed 70 and gave 56 false warnings. Repeating yesterday's cycle missed 34 and gave 139 false warnings.

A majority vote missed 61 events with 56 false calls. Any member missed 45 with 77 false calls. Requiring unanimity missed 125 with 43 false calls. In 2024 the average missed 89 versus 84 for persistence.

## Physics

Variation in the operating choice cannot represent every cause of warm water.

## Prediction

None of the voting rules met both requirements.

## Decision

Do not change the thermal warnings.

## Limitations

Register before seeing the earlier ORF data. Historical stress tests use only the existing locally preserved records and the 20 earlier queries from the previous transfer. No new source queries, withheld 2025 measurements, model edits or issued water-temperature competitor. August through early November 2021 and 2022 at the hatchery test an unseen temperature series. Some lower-river data, the 2023, 2024 and 2026 summers and spring had already been examined. Use the 2006 planning objectives as hypotheses. Actual valve operations, reservoir temperature profiles and obligations for these specific days are not known.

The temperature objectives and historical storage reference are hypotheses. We cannot identify actual operations, cold-pool depth or fish outcomes from the water-temperature gauges.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to apply the same 27 scenarios to the preserved records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-heat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-control-heat-20261229.json)
