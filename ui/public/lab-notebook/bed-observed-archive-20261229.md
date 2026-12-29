# What do the archived current profilers actually measure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-archive-20261229.html) · Observed tidal shear and flow reversals · 2026-12-29 · completed

Four NOAA stations and six of nine initial USGS station periods have sufficient simultaneous depth coverage. Use actual sample times and the agency-specific sign conventions.

## Question

Are the Bay, Hudson and USGS profiles compatible with a measured near-bed versus upper-column reversal test?

## Method

Use NOAA CO-OPS observed currents at all bins with GMT and metric units, checked against a brief English-unit response for speed conversion, deployment direction, depth and six-minute sample spacing. Retain unavailable samples. Stop on a rate limit. Preserve hashes, request times and identifiers without distributing raw files.

Independently obtain USGS ScienceBase 10.5066/P14QSDXY and its metadata. Check publisher MD5 and byte count. Identify site labels, file structure, sign, time, wet support and missing codes. Treat the instrument range as height above the current profiler. Test regularity separately from missing readings.

## Measured

Require known site, deployment coverage and clock, upward orientation, enough wet bins to identify independent upper and lower layers and an unambiguous signed along-channel velocity. Require at least 80% valid matched timestamps in each reported 14-day block, flag shorter or weaker support, and retain the coverage audit even if a study cannot run.

## Results

At Roe Island Channel, 6,719 of 6,720 expected timestamps were present. At Carquinez Strait the clock started five minutes after the hour. The Middle Point record contained one five-minute interval. All four surveys were sampled every six minutes nominally, including Hudson River Entrance.

The 240 NOAA English-unit samples agreed with the metric readings within 0.000263 m/s. The USGS profile ZIP matched the publisher’s MD5 and length. All 23 acquisition receipts include SHA-256. A fresh-scratch coverage replay reproduced the inventory exactly.

The USGS source uses fixed Pacific standard time and positive downstream velocity. Six 28-day profiles passed the wet-bin and both-fortnight coverage checks. CM31 was absent in August 2021, TOL was too short that August and absent in August 2022.

## Physics

These instruments can distinguish sampled layers. Known range, orientation and water depth do not remove fouling, near-surface interference and point-to-channel differences.

## Prediction

This inventory has no forecast result. The June and September 2022 follow-up velocity windows remained unexamined for this step.

## Decision

Use the supported profiles for research, keep all gaps and preserve source records separately. No operating change.

## Limitations

Quality flags, a known nominal clock and a regular array do not prove the meter is correct. Zero current must remain distinguishable from absent data. Profiles are single locations, not river discharges.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · The inventory reader stopped on a loop-index error before reporting any field result. The second freeze retained the original file and corrected the row count without changing the data or masks.
- 2026-12-29 · Use the supported profiles for research, keep all gaps and preserve source records separately. No operating change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-observed-archive-20261229.json)
