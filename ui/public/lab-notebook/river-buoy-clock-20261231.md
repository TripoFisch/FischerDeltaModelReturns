# Can a repeat buoy download preserve the first receipt of a reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-buoy-clock-20261231.html) · Forecast verification · 2026-12-31 · completed

The buoy adapter kept all 31,871 readings available at the earlier cutoff. The previous storage method left 35 visible. Committing one file at a time reduced median file-backed write time by 55 percent in the replay.

## Question

Can the buoy adapter keep the original time we received an unchanged reading without changing the measurements, the forecast inputs or the refresh schedule?

## Method

Use the same read-only observation snapshots and common interval as river-receipt-identity-20261231. Replay the observed refreshes in separate copies of the actual observation store. Use the earlier receipt for each starting row. For rows in the later copy fetched after the forecast origin, replay batches by their actual receipt time. Do not supply origin-time readings from the future. Compare the conventional writer and the proposed buoy writer without updating archived data.

Require identical observation values, qualifiers, series units, row counts, current persistence predictions and latest refresh times. Compare every version with the independently reconstructed sequence. At the historical cutoff require recovery of every otherwise hidden unchanged buoy observation, without admitting later corrections or newly arrived values. Match the current baseline values and timestamps. Its receipt hash may change for future captures. Preserve the previously frozen baseline. Require identical default and tagged-source behavior, including salt restart samples at Grizzly Bay with its six-hour lag.

Exercise the buoy adapter on both weather and ocean records, empty and partial batches, reordered and duplicate times, nulls, corrections and a return to a previous value. Check fresh in-memory stores, reopened files and a preexisting store without an endpoint table. Time eight paired replays per policy in alternating order using fresh stores both in memory and on disk. Count every changed SQLite row, including endpoint contacts. Require at least 90 percent fewer modified rows and no more than a ten percent increase in median refresh time in either setting. A failure keeps this work experimental.

The first untagged writer passed the data checks and reduced row changes. File-backed median time rose from 772 to 893 milliseconds, exceeding the ten percent limit. Keep those measurements as the unsuccessful first trial. The next test will write each decoded buoy file in one transaction so a bad field leaves the whole earlier file intact.

Reuse the fixed clocks, series, eight alternating pairs per storage method and all original criteria. In the replay, allow grouping only for the same buoy and exact receipt second. Group the weather instruments present in that second together. Keep salinity separate and put water temperature alone because it can appear in either file. Actual adapter tests must also cover atomic rollback across parameters, repeated queries before and after a file refresh, missing readings, missing station columns and an unmodified salt initialization. The published measurement times, values, units and first receipts must survive reopening. Keep every other source on the original writer.

The first file-based implementation passed all original criteria. An extra in-memory diagnostic found a schema query before every untagged endpoint lookup. Ten thousand lookups averaged 6.24 microseconds versus 3.24 for the original writer. Test a positive cache for table existence. Do not cache an absent table, since another writer may add it. Keep all data and performance gates and repeat both storage tests. Require only one schema probe in ten thousand lookups once the table exists, a lower median lookup time than the uncached variant and detection of a table installed from a second connection. Report the remaining lookup cost versus the original source. This only measures bookkeeping and carries no prediction claim.

## Measured

Counts of buoy observations available at the original cutoff, corrections and latest contacts.

Records modified and elapsed time for matched in-memory and file-backed writes.

## Results

The first implementation kept the right receipts, but writing each parameter separately took 893 ms instead of 772 ms on disk. That missed the ten percent limit. We rejected it. Grouping fields from the same file brought disk time down to 403 ms against a matched 791 ms.

A separate diagnostic found a repeated check for the new table. Remembering that the table exists cut 10,000 schema checks to one. Median lookup time fell from 5.81 to 3.59 microseconds. The original store took 3.13 microseconds. The reader also recognized a table installed later from another connection.

In the final eight paired trials the file-backed median fell from 817 to 371 ms and CPU time fell from 72 to 52 ms. In-memory time fell from 55 to 44 ms. The new method used 16 transactions instead of 33 and changed 448 rows including refresh clocks, compared with 32,251.

All 32,286 buoy readings in the final window had the expected measurement time, value, qualifier and unit. All 33 latest contacts and current persistence baselines agreed. The new storage method retained all 31,871 previously available measurements at 04:45 UTC. Only 35 remained visible under the earlier policy. The revised cutoff query found a recent baseline for 32 series instead of zero.

All 1,228 conductivity samples in the salt initialization matched at 16 gauges, including 100 at Grizzly Bay. The 84 focused tests passed with the original salt calibration fixtures. These checks did not rewrite any historical scores.

## Physics

A reading time, its arrival and a later contact with the buoy service answer different questions. Only an actual revision changes the receipt of the stored observation.

## Prediction

Current measured values and persistence predictions were unchanged. More of the original evidence remained eligible for a historical availability check. No forecast error was scored.

## Decision

Retain the atomic rolling-file writer for NDBC only. Preserve previous receipts as stored and leave tagged forecasts, other sensors and the Delta salt calculation on their existing paths.

## Limitations

The two snapshots can miss intermediate corrections. A first receipt here describes the current uninterrupted version. It cannot restore an earlier version after an overwrite.

The replay grouped weather fields only at the same buoy and receipt second. It kept water temperature separate because two files can report it. Exact source file boundaries are unavailable. Timing excludes download, parsing and solving the model. Disk load varies.

The short common window supports the persistence test. It is too short for fitting the tide baseline.

## Reproduction

Use the two snapshot fingerprints, frozen source revision and commands in the study README. The single and uncached results retain the intermediate source hashes. Use the lookup diagnostic to measure endpoint overhead separately.

## Record history

- 2026-12-31 · Registered the two archives, eligibility requirements, comparison methods and performance thresholds before implementing the store change.
- 2026-12-31 · Retained the failed disk timing gate for individual writes. Registered an atomic per-file writer before implementing or evaluating it.
- 2026-12-31 · The file-based writer passed. Registered a check for redundant schema lookups before changing the lookup path.
- 2026-12-31 · Retain the atomic rolling-file writer for NDBC only. Preserve previous receipts as stored and leave tagged forecasts, other sensors and the Delta salt calculation on their existing paths.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-buoy-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-buoy-clock-20261231.json)
