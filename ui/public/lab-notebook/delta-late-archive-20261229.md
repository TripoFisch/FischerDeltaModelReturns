# How much of the November salt error is still invisible to the archive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-late-archive-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A fresh agency retrieval recovered 34,639 verification points. The two largest newly visible misses are at National Steel and near Sherman Island.

## Question

Later sources may record previously absent stations. Are nominally new measurements actually the same instrument?

## Method

Follow the archive comparison with a second source retrieval from the original state CDEC JSON service. Request event conductivity for the same stations and post-issue days only. Trim any query buffer to the fixed window without extending beyond the original period. Identify gaps and changed values, including zero/missing sentinels and qualifiers. Check the method on the overlapping stations, retain all conflicts and sensitivity to bin coverage. Score the original predictions at exclusively recovered times. Compare separately at gauges with pre-existing holds.

## Measured

Require UTC identity on common values with the Dec 4 archive or explicitly report disagreement. No injection of post-issue or later-retrieved observations into a historical state. Do not use a recovered record to claim prospective skill.

## Results

The public JSON series agree exactly with all 19,505 overlapping original observations. The late archive and public service overlap on 48,791 readings. Three Threemile readings differ, all by at most 3 µS/cm. The original data always take precedence, followed by the fixed archive.

After the existing spike screen, 42 of 43 locations could be scored. The 17 new stations averaged 294.20 µS/cm RMSE in the merged record. BDL is still absent. National Steel and Sherman Island had errors of about 1,564 and 1,163 µS/cm on 1,325 readings each.

Across the 42 supported stations the merged mean was 516.90 µS/cm. The original 25 had averaged 655.79 on the original clock. The difference reflects a change of coverage, with no model change.

## Physics

The service provides meaningful checks across most of the missing area. Limited revisions demonstrate why archived comparisons still matter.

## Prediction

The predictions predate this retrieval. New sites provide supplemental tests only. No original last-reading comparison was added.

## Decision

Use the extended observations to challenge candidates. Keep the original targets intact and continue to show the unavailable station.

## Limitations

Revisions and automated filtering can change the recovered sample. The service reader excluded 174 additional suspect readings with the pre-existing screen.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-late-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-late-archive-20261229.json)
