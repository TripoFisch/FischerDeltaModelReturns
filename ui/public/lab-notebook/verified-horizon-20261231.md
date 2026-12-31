# How far into day 14 did the last measured comparison reach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/verified-horizon-20261231.html) · Forecast verification · 2026-12-31 · completed

The Delta gauges had matches on all fourteen days. Their final matched targets ranged from 316.47 to 334.85 hours after publication. No previous score changed.

## Question

Does a measurement on each day mean every gauge was verified to hour 336?

## Method

On the original 30-day nine-region archive, group each measure by unique station and publication after the existing source and measurement checks. Only for complete 14-day samples, find each group’s latest matched target minus actual publication, in seconds. Report minimum, median, maximum and count by quantity and geography. Count the Delta separately as an overlapping area. A measurement may be slightly offset in time, so use the target timestamp.

Remove the added fields in a copy. Require exact equality of all previous results and their ordering against the frozen archive. The new range must remain within day 14 and its count cannot exceed that day's pair count. Include sparse early-ending tracks, duplicate reaches and unsupported days in synthetic controls. Do not infer expiry of the forecast product from absence of a measured pair.

## Measured

Last matched target in hours after publication, complete station-forecast counts and unchanged scores.

## Results

All 11 complete quantity groups across the nine regions and overlapping Delta area satisfied the day 14 limits. Removing the new metadata reproduced the frozen results exactly, including ordering, station counts and errors.

Among 552 Delta conductivity station forecasts, the median last matched target was 334.81 hours after publication. The earliest final match was 316.47 hours and the latest 334.85. Day 14 therefore cannot be interpreted as exactly 336 hours.

The last matched target for the 26 Columbia flow station forecasts ranged from 334.39 to 335.40 hours. Four regions had only shorter or incomplete matches and got no last-day claim.

## Physics

The measurement schedule and recorded target clocks affect the evidence available. No physical model changed.

## Prediction

Unchanged forecasts and measurements. The new ranges describe the evidence for each lead and do not measure nominal product length.

## Decision

Retain the actual target ranges on regional reports. Keep the direct Delta comparisons on their own paired sample.

## Limitations

The comparator table uses a different paired sample. It cannot inherit last-target counts from this regional archive.

## Reproduction

Run tools/validation/forecast_evidence_20261231/score.py STORE regions OUTPUT.json --as-of 2026-12-31T00:00:00Z, then compare.py OUTPUT.json. Run pytest on test_horizon.py for incomplete, duplicate and shifted measurements.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Verified exact recovery of the previous results in every area before retaining the additional time information.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/verified-horizon-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/verified-horizon-20261231.json)
