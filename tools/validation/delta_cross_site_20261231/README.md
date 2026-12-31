# A 43-site Delta forecast check using other stations as possible donors

The first question is whether the original field estimates match the measured channel. A separate transfer test asks whether a discrepancy follows a modeled water route better than simple geographic proximity. **No observed forecast hours were available when the issue was locked.**

## Clocks and provenance

All times are UTC on 31 December 2026 except the final target. The numerical Delta issue was 00:15. The regional publication clock was 01:15 and its archive was assembled at 02:23. This independent supplement has a later nominal start at 06:00.

* The original detached measurement store covered 25 of the 43 prior CDEC stations. We consulted the [DWR station catalog](https://cdec.water.ca.gov/dynamicapp/staSearch) for all 43 and requested event sensor 100 for the missing 18 only. The last permissible reading in the initial acquisition was at 05:00. [Station receipts and coordinates](metadata.json) and [series and channel receipts](receipt.json) give the actual acquisition evidence.
* We completed the initial capture at 05:14:19 and sealed the supplementary issue at 05:17:40. The underlying model is older. The added CDEC observations **were not proven available to the earlier 00:15 model**. These files support a separate 06:00 trial. The first eligible observation time is 06:15 and the last is 14 January 2027 06:00. No sensor feedback from those targets is used.
* This is distinct from the later public-cycle ledger experiment. Here Sturgeon and the DSM2-fed reference both publish channel concentration means at the assigned locations. Their numerical inputs and preparation can differ. A paired estimate at a location is possible, but this trial cannot isolate the effect of the solver alone.

## Who is included?

The earlier [43-site contract](../bay_reaches_20261229/station-clocks.csv) defines the three groups. BDL lacks event sensor 100. CSE is 585 m from its assigned channel, PPT 1,332 m. We excluded these three without choosing a nearer channel. GZL and PCT are near their channels but over a kilometre from the assigned along-channel position. The receipt flags them. A channel average remains a coarse approximation of a point instrument there.

| Group | Listed | Paired fields | Possible directed donor |
| --- | ---: | ---: | ---: |
| No record in the prior store | 18 | 17 | 8 |
| Earlier designated evaluation sites | 8 | 6 | 5 |
| Remaining monitored stations | 17 | 17 | 9 |

Each of the 40 verified points has 1,344 predictions from each unadjusted branch. That is forecast coverage, with scoring still pending. The archived regional configuration supplies channel IDs and distances in feet. Five named outputs use the corresponding positions from the [prior archived campaign](../bay_channels_20261229/case-inputs.json), verified against its eight evaluation points. Both geometries must agree on the endpoints and channel length. CDEC coordinates must lie within 500 m of the assigned waterway. Each branch resolves its own element index.

## The test

Use only the 17 supply stations as possible sources of a discrepancy, excluding the target channel itself. Take the measured minus Sturgeon difference over the 25 hours before the Delta issue, giving each observed hour equal weight and requiring at least 18 valid hourly groups. Preserve the earlier Sturgeon initialization, including any other gauges already used there.

* For each direction, use the smaller of the positive signed flows at both ends divided by the channel area. Dry, unavailable or internally reversing intervals contribute zero. Average across the 100 quarter hours. Seek the shortest directed travel time between the two original positions, with a 25-hour limit. Use explicit channel links only. This is a connectivity test. It cannot reconstruct actual particle paths or prove signal transmission.
* For the same target also test the geographically nearest available donor. Four of the eight possible primary transfers choose the same site either way. The registered majority test against the geographic control may therefore be uninformative. Some additive estimates would produce physically invalid conductance and are marked missing. Retain these losses of support.
* Separately show a local discrepancy estimate and holding the latest available reading or the preceding 25-hour mean. No candidate feeds water or salt back into the model. Compare native fields on all matched hours regardless of alternative support.
* Retain the first valid observation for each clock and site. Keep revisions and rejected timestamps. Pair at identical observation instants. Each metric reports samples, RMS, signed bias and median absolute error in µS/cm. Daily and lead-range views remain provisional until the complete window has elapsed. Require 269 of 336 hourly groups, even if several samples occur per hour. Within 5% of the comparison error is a tie. A primary cohort decision requires at least five distinct channels, majority wins and lower median station RMS against both the uncorrected field and the geographic comparator, with no majority loss against holding or the reference. One issue does not justify deployment.

## Reproduction

Use the runner environment and the original detached archives on the private compute server. The output directories are write-once. Pass a copy of the monitoring store for the 25 original stations. A later monitor with ten days of recent data must overlap an earlier snapshot. The initial and future CDEC captures, prediction arrays and individual station records remain private.

```sh
study=tools/validation/delta_cross_site_20261231
export PYTHONPATH=python
python "$study/checks.py"
python "$study/paired_issue.py" "$cycle" "$maps" "$archive/initial" "$trial" --verify
python "$study/network_stations.py" "$archive/$timestamp" --store "$monitor"
python "$study/evaluate.py" "$trial" "$archive" "$report"
```
