# What if the hatchery target varies inside the allowed range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-targets-20261229.html) · Feather intake operating uncertainty · 2026-12-29 · completed

Averaging 27 scenarios reduced day-14 error at both upstream gauges in all five autumns relative to the daily hold.

## Question

Will uncertainty about how much water to blend stop us from cooling the river twice?

## Method

Use the previous September forecast controls. Average over 27 repeatable scenarios. Each preserves one offset for the whole fortnight and distributes the scheduled change evenly across one, three or seven days. Cap each change at the amount still needed to reach its scenario goal. Hold previous means outside transitions. Confirm exact agreement with the previous equations at the central goal.

## Measured

Primary ensemble takes equal weight over one-degree Fahrenheit offsets from −4 through +4 and one-, three- and seven-day ramps ending on the specified date. Bound the change by the signed scheduled increment and the gap to the offset goal. No tuning or choosing a better mixture. Compare against repeating the previous daily mean, the simple calendar change and the bounded three-day change. Require lower root mean square errors on both all days and day 14, at ORF and FRA in both earlier autumns, ≥80% physical support and no extra six-hour missed or false warnings against persistence. Test transfer separately on all three later spring and fall seasons. No added error above 0.05°C at any lower site, and gains over the original calendar routing and persistence at day 14 in every autumn. Remain in research in all cases.

## Results

In 2021 the hatchery result improved from 0.730 to 0.709°C, and the riffle from 1.119 to 1.097°C. In 2022 the corresponding changes were 1.073 to 0.894°C and 1.089 to 1.031°C.

In 2024 and 2026 the riffle day-14 errors fell from 1.031 to 0.921°C and 1.696 to 1.510°C. The simple calendar change still beat the 27 choices at the riffle in 2021 and 2023.

## Physics

Temperature choices within the documented range can limit how far already-cold water cools.

## Prediction

The gain relative to a held daily mean did not satisfy every baseline and warning criterion.

## Decision

Keep as a research option for autumn cooling.

## Limitations

Register before seeing the earlier ORF data. Historical stress tests use only the existing locally preserved records and the 20 earlier queries from the previous transfer. No new source queries, withheld 2025 measurements, model edits or issued water-temperature competitor. August through early November 2021 and 2022 at the hatchery test an unseen temperature series. Some lower-river data, the 2023, 2024 and 2026 summers and spring had already been examined. Use the 2006 planning objectives as hypotheses. Actual valve operations, reservoir temperature profiles and obligations for these specific days are not known.

The temperature objectives and historical storage reference are hypotheses. We cannot identify actual operations, cold-pool depth or fish outcomes from the water-temperature gauges.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to apply the same 27 scenarios to the preserved records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-targets-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-control-targets-20261229.json)
