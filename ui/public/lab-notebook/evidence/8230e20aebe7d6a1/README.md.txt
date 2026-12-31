# What the first half day can measure

These tables describe observations available to the registered experiments. They do not rank forecasts. The comparisons have different clocks, stations and requirements. Treat each row as a separate question. Several experiments use the same instrument.

The two groups are labeled by the 07:15 and 12:15 UTC monitor times. The independent wind, pump, Delta and current-meter checks use their own actual capture clocks in audit.json. The first direct collections were near 07:30 UTC. The first current-meter file was a deliberate dry check before any eligible time. The radar comparison has a single acquisition with no valid target, recorded separately. These are the December 31, 2026 morning studies only.

## Reading the tables

* In support.csv the earlier and later columns count series with at least one matched sample. A series can be a station, variable or alternative model location. The minimum and maximum are counts per series. Increased and decreased refer only to the number of matches.
* In counts.csv a blank field means the original verifier did not report that item. Zero means it reported no usable matches. Where available the exact and provisional counts are subsets of the paired count. Hours and individual readings differ when instruments report more than once per hour.
* For water, the extra starting estimates share some stations with the primary group. Renewal checks the temperature estimate and revision compares two issues. Each comparison keeps its own targets. Currents use the registered meter deployments.
* The two wind quantities describe the same buoys with different reporting heights. Changed denotes the later part where the proposed forcing differs. No changed hour is due on the first day.
* Each pair of inlet or downstream segments at the same pump station represents alternative predictions for that gauge. The gate comparison here counts only the channel reference at the two registered positions. The Delta transfer comparison requires the additional transfer estimates to be available. Do not add these counts to the native subset.

## Reproduction

Use the original frozen forecast directories and the time-stamped outputs of the separate water, renewal, revision, wind, current, pump, gate, cross-site and radar verifiers. PRIVATE_ROOT contains the two detached monitors, china219, validation227, the direct score folders and the original radar verification. The program checks monitor digests, observation clocks and forecast status before constructing tables. It refuses to select among multiple collection versions. Compare both input and output digests where these records are retained.

```sh
python -m pytest -q test_first_support.py
python first_support.py PRIVATE_ROOT NEW_FOLDER
```

A gap in these first records could reflect ingestion delay, a different reporting interval, flags, an absent mapping or a missing instrument reading. Do not fill it with a newer forecast. Keep subsequent measurements tied to their actual source, timestamp and receipt.
