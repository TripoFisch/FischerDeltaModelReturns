# Can we locate the historical thermometer in the Thermalito outlet channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-history-inventory-20261229.html) · Historical outlet thermometer · 2026-12-29 · completed

A historical thermometer measured the release channel itself downstream of Thermalito Afterbay Dam.

## Question

Is there a direct observation of water released from the afterbay, distinct from both the reservoir and the receiving river?

## Method

Use USGS annual station descriptions and, only if remaining within the approved joint 35-call quota, one dated daily-water-temperature query for 11406920 over 1987–89. If the quota permits, query the same station's discharge over the same dates. Preserve units, statistic, identity, quality, gaps and time conventions. Cross-check against reported daily thermal extrema. No retries. Stop on rate limits.

## Measured

Require an unambiguous daily temperature quantity, compatible units and enough independent days to justify the comparison. Preserve missing values, applicable flags, and calendar versus water-year boundaries. No extrapolation to current operations or modification of production.

## Results

USGS 11406920 lies 955 feet downstream of the dam in the outlet channel. All 1,096 days in 1987–89 have approved highs, lows and discharge. No daily mean temperature was returned.

The independent file check matches the published water-year maxima of 25.5°C on June 14, 1988 and 24.5°C on June 23–25, 1989. Both water-year minima match as well.

## Physics

This station samples one outgoing source before it joins the low-flow reach. It differs from reservoir and receiving-river locations.

## Prediction

The files describe historical operating conditions and cannot supply a temperature for modern launches.

## Decision

Retain the release observations as historical benchmarks with their source and timing limits.

## Limitations

Historical upper Feather outlet only. The original USGS water-year report describes station 11406920 on the outlet channel, separate from reservoir station 11406870 and the modern CDEC gauge below the confluence. Use water temperatures and, where available, discharge in calendar years 1987 through 1989 only. No use as a current forecast control. Three years of overlapping summer predictions do not establish modern release behavior or fish distribution.

The 1988 and 1989 annual high temperatures appeared in station reports viewed before the forecast comparison. The issue dates and actual recording latency are hypothetical. Forecasts and successive weeks overlap.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-history-inventory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-history-inventory-20261229.json)
