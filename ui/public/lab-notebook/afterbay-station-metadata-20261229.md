# Is a public thermometer available inside Thermalito Afterbay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-station-metadata-20261229.html) · Thermalito Afterbay gauge · 2026-12-29 · completed

The public reservoir catalog has only 1968 daily temperature extrema for the registered site.

## Question

Does the USGS catalog support hourly water temperature through the June 2024 and 2026 warm periods?

## Method

Request the public time-series catalog for station 11406870 and parameter 00010 in the agreed anonymous slot. Keep all returned series and instantaneous identifiers separately. If present, check June 11–23 in 2024 and 2026 only. Three requests total, no retries. Stop on any rate limit or uncertain source identity. Distinguish missing catalog support from a physically absent thermometer.

## Measured

Require a complete response, documented water temperature in degrees Celsius, one identifiable instantaneous series and a minimum of 96 simultaneous hours in each year. Do not silently replace a missing stream with nearby daily means. Keep unresolved linkage and gauge ownership issues explicit.

## Results

One USGS request returned two Celsius time series, one daily maximum and one daily minimum. Their dates run from May 24 through September 30, 1968.

No instantaneous temperature series at 11406870 met the 2024 or 2026 comparison requirements. The conditional point requests were skipped.

## Physics

This identifies what the catalog can supply. It cannot exclude a separate thermometer elsewhere in the reservoir.

## Prediction

The catalog offers no modern hourly history for initializing a forecast.

## Decision

Keep this location out of the modern predictor set and check the separate release channel.

## Limitations

Bounded public check at USGS-11406870. No 2025 readings. The location page advertises a temperature record between 2024 and 2026, but that alone cannot establish continuous, representative or independent reporting. Preserve date, timezone, sensor identity, units and status. The reservoir and its outlet are separate physical locations.

The catalog check covers one USGS monitoring location and parameter. An agency may hold other unpublished or separately cataloged observations.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-station-metadata-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-station-metadata-20261229.json)
