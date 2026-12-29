# How sensitive is an apparent gain to the reporting clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-checks-20261229.html) · Feather intake operating uncertainty · 2026-12-29 · completed

The 2022 riffle gain survived a one-hour delay but the hatchery gain varied by selected starts.

## Question

What changes under a one-hour observation delay?

## Method

Withhold the final measured hour at every launch and repeat the primary autumn test under the alternate civil-time reading. Use equal-date and disjoint windows, as well as complete unflagged hourly targets, and record where changed forecasts actually mattered. In spring score the available common support and report narrower coverage.

## Measured

Primary ensemble takes equal weight over one-degree Fahrenheit offsets from −4 through +4 and one-, three- and seven-day ramps ending on the specified date. Bound the change by the signed scheduled increment and the gap to the offset goal. No tuning or choosing a better mixture. Compare against repeating the previous daily mean, the simple calendar change and the bounded three-day change. Require lower root mean square errors on both all days and day 14, at ORF and FRA in both earlier autumns, ≥80% physical support and no extra six-hour missed or false warnings against persistence. Test transfer separately on all three later spring and fall seasons. No added error above 0.05°C at any lower site, and gains over the original calendar routing and persistence at day 14 in every autumn. Remain in research in all cases.

## Results

With the final hour removed, 2022 day-14 error at the riffle was 1.027°C against 1.086°C holding the earlier mean. With an alternative civil clock it was 1.027 versus 1.089°C.

At the hatchery in 2022, all-lead error over seven disjoint starts was 0.813 versus 0.719°C for the hold. Across every complete unflagged target it was 0.785 versus 0.956°C.

## Physics

Overlapping forecasts sample each individual episode many times.

## Prediction

The point estimates depend on the set of dates used for comparison.

## Decision

Keep the coverage and independent-date requirements.

## Limitations

Register before seeing the earlier ORF data. Historical stress tests use only the existing locally preserved records and the 20 earlier queries from the previous transfer. No new source queries, withheld 2025 measurements, model edits or issued water-temperature competitor. August through early November 2021 and 2022 at the hatchery test an unseen temperature series. Some lower-river data, the 2023, 2024 and 2026 summers and spring had already been examined. Use the 2006 planning objectives as hypotheses. Actual valve operations, reservoir temperature profiles and obligations for these specific days are not known.

The temperature objectives and historical storage reference are hypotheses. We cannot identify actual operations, cold-pool depth or fish outcomes from the water-temperature gauges.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to apply the same 27 scenarios to the preserved records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-checks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-control-checks-20261229.json)
