# Does uncertain temperature control transfer to a warming request?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-season-20261229.html) · Feather intake operating uncertainty · 2026-12-29 · completed

Cooling and warming scenarios need separate evidence.

## Question

Will the same physics improve summer as well as autumn?

## Method

Apply all scenarios at the documented June 1 and 16 changes. Keep the earlier 39 starts, exact station and date masks, and no additions to the last daily mean except the scheduled response. Test 2023, 2024 and 2026 independently. Repeat in fall on the 96 starts per year. Use only the 2021 and 2022 fall periods from the separate transfer.

## Measured

Primary ensemble takes equal weight over one-degree Fahrenheit offsets from −4 through +4 and one-, three- and seven-day ramps ending on the specified date. Bound the change by the signed scheduled increment and the gap to the offset goal. No tuning or choosing a better mixture. Compare against repeating the previous daily mean, the simple calendar change and the bounded three-day change. Require lower root mean square errors on both all days and day 14, at ORF and FRA in both earlier autumns, ≥80% physical support and no extra six-hour missed or false warnings against persistence. Test transfer separately on all three later spring and fall seasons. No added error above 0.05°C at any lower site, and gains over the original calendar routing and persistence at day 14 in every autumn. Remain in research in all cases.

## Results

In spring 2023 the 27-scenario mean reduced day-14 error at the riffle from 1.803 to 0.860°C. In 2024 and 2026 it raised error from 0.861 to 1.402°C and from 1.281 to 1.553°C.

The accompanying 2026 hatchery forecast also lost to holding the day, at 1.134 versus 0.717°C. The 2026 spring Gridley result had 27 evaluated final days across 39 starts.

## Physics

Different seasonal responses are consistent with uncertainty about source control.

## Prediction

The warming transfer failed independently of the favourable autumn results.

## Decision

Reject all-season use.

## Limitations

Register before seeing the earlier ORF data. Historical stress tests use only the existing locally preserved records and the 20 earlier queries from the previous transfer. No new source queries, withheld 2025 measurements, model edits or issued water-temperature competitor. August through early November 2021 and 2022 at the hatchery test an unseen temperature series. Some lower-river data, the 2023, 2024 and 2026 summers and spring had already been examined. Use the 2006 planning objectives as hypotheses. Actual valve operations, reservoir temperature profiles and obligations for these specific days are not known.

The temperature objectives and historical storage reference are hypotheses. We cannot identify actual operations, cold-pool depth or fish outcomes from the water-temperature gauges.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to apply the same 27 scenarios to the preserved records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-control-season-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-control-season-20261229.json)
