# Does a second download erase when we first knew a Delta reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-20261231.html) · Forecast verification · 2026-12-31 · completed

A repeated download had hidden 718 of 719 known Bacon Island readings from the earlier cutoff in a controlled replay. Retaining the receipt of unchanged observations kept all 719 and reduced database work.

## Question

Can we retain the first receipt of an unchanged CDEC sample through repeated polls without losing a correction, a flag or the newest contact time?

## Method

The last pre-issue observation at Bacon Island is often six hours and fifteen minutes old when reconstructed from earlier captures. A repeated fetch replaces the arrival time in the current snapshot. Test how two writers behave when given the same already-screened measurements twice. Do not assign earlier arrival times to any historical observation, and do not change an issued score.

Use every CDEC series present in the final 16 days of the frozen 31 December archive. Give two disposable databases the same series, station and parameter ordering, values and qualifiers. Repeat an overlapping window with one hour of new readings. Compare resulting values, qualifiers, record counts and last refresh times. Count repeated inputs and how many remain available to the first synthetic receipt cutoff. Test revised values, returning values, tagged inputs, empty results, backfill, rollback and both single-site and grouped fetches. Tagged batches use the old writer. Only untagged CDEC observations can use the repeat-aware store. Include a second replay of consecutive saved Bacon Island station files on their original clocks and audit other Delta stations. Do not infer that a value was present at a time without prior receipt evidence.

Time at least five paired on-disk repeat passes in alternating order. Record SQLite change counts separately from elapsed time and CPU. Adopt only if current values, flags, refresh semantics, counts and all ordinary adapter tests agree, unchanged values survive the earlier cutoff, a revision never inherits an earlier arrival, and the repeat workload has lower median CPU and elapsed time. Do not change unrelated stores, the source polling schedule, scoring windows or existing archives.

## Measured

First-receipt retention, tagged batches, revisions, exact current-series equality, refresh time and observed SQL modifications.

Paired repeat time and CPU cost on Bay. No forecast accuracy is inferred.

## Results

All 188,804 readings across 570 CDEC series reached the same current values, units, flags and refresh clocks after each of six repeat passes. One flagged series stayed on the original path. The repeat-aware writer preserved all 187,963 eligible earlier receipts. The first timed pass added 458 observations.

Median SQL modifications fell from 188,804 to 953 per repeated pass. Median elapsed time on Bay fell from 13.57 to 11.86 seconds and median process CPU from 0.608 to 0.573 seconds. These are local database timings for a large overlap. They do not measure network download speed.

On two saved histories per point, 23 Delta conductivity records retained 40,587 repeated values at the earlier cutoff. Holland Cut retained 2,775 rather than four. Dutch Slough retained 2,847 rather than four. No values in that overlap changed, so the revision, flag and rollback paths were tested with synthetic inputs. All 78 focused adapter and buoy tests passed.

## Physics

The observer clock is part of the evidence for what a model could have known. This change cannot improve the actual response time or calibration of an instrument.

## Prediction

This protects subsequent forecast inputs and verification history. No past forecast was rescored, and no predictive gain is claimed.

## Decision

Retain repeat-aware writes for untagged CDEC measurements in both download paths. Preserve the tagged path and the previously issued records. Check eligibility on subsequent real snapshots.

## Limitations

The 16-day overlap is a stress case. The saved station snapshots reflect a real polling sequence but do not reproduce all upstream provider responses. The already archived raw receipts stay unchanged. This improves future evidence only.

## Reproduction

Use replay.py against the original 31 December snapshot and the focused tests in README.md. The six timing pairs use disposable files and alternating writer order.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Retain repeat-aware writes for untagged CDEC measurements in both download paths. Preserve the tagged path and the previously issued records. Check eligibility on subsequent real snapshots.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-clock-20261231.json)
