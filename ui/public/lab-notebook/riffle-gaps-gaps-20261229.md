# Do brief daytime telemetry gaps have the same effect as late data?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-gaps-20261229.html) · Thermal sensor reporting gaps · 2026-12-29 · completed

The timing of gaps changed which reconstruction worked best.

## Question

Would masked peak hours benefit from a different physical approach?

## Method

Independently withhold the last hour, six daylight hours, the first six hours, and six evenly spaced hours. Keep original support rules and both earlier-year tests. Calculate errors in the hidden measurements only where the raw thermometer originally recorded complete unflagged days. Compare profile reconstruction methods and the prior flat fallback.

## Measured

The primary correction retains all complete days and, for incomplete supported days only, uses the median centred profile from the six preceding complete daily slots. Retain the earlier mean forecast, 18-hour input threshold and last reading within three hours. Require lower hourly and sixth-warmest-hour errors over all dates and day 14 under a final-hour embargo in both later years, no added misses or false alarms at six hours above 17.5°C, and no new damage above 0.05°C with natural or civil-clock gaps. At least ten naturally incomplete starts per year are required for a claim about field performance. Insufficient support retains this as a diagnostic.

## Results

For six missing daytime hours, two periodic waves reduced masked thermometer error from 0.838 to 0.170°C in 2024 and from 1.282 to 0.495°C in 2026.

When six gaps were evenly spaced, linear interpolation gave 0.046 and 0.138°C. With the earliest block absent it gave 0.427°C in both years.

## Physics

Nearby valid observations help interpolate a short gap. A long block removes the information needed to bracket the daily maximum.

## Prediction

The reconstruction score describes input quality only.

## Decision

Preserve separate tests of clustered and isolated losses.

## Limitations

Apply archived 2023, 2024 and 2026 weather and standard water data. Earlier studies reviewed these dates. Biological screens and observations stay at the original thermometer, no issued comparator, no 2025 or new requests, no forecast change. Known timing uncertainty makes the final reported hour an important operational issue. We never fill a verification value. Artificial gaps demonstrate sensitivity at known missing times and cannot establish how real missing data arise.

The last-hour test represents a delayed report. The remaining field cases are too few to establish performance when a sensor actually fails.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original records and missing-hour masks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-gaps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-gaps-gaps-20261229.json)
