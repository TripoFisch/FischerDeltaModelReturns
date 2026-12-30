# Were archived forecasts actually online before each Delta issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-availability-20261230.html) · Weather and runoff · 2026-12-30 · completed

NOAA published all six selected forecast runs before their corresponding Delta issues.

## Question

Can a public archive provide verifiably early weather forecasts for MTR cell 116,114 across all six development issues?

## Method

Use only origins 19 August, 3 September, 3 and 18 October, 2 November at 08 UTC and 19 November at 12 UTC, all 2026. Inspect prior internal control, NOAA and public forecast catalogs, no keys or observations substituted. Prefer GFS 0.25 degree atmospheric forecasts from the latest six-hourly cycle starting at least six hours before issue. Use an earlier run only if the primary run cannot substantiate availability. Check at least one early target and one near day fourteen. If unavailable, check smaller public forecast archives and document outages.

## Measured

Pin exact run, valid time, field and source URL. Use the source object publication receipt or an equivalent archive timestamp to verify availability before issue. Distinguish nominal cycle times and actual dissemination. Do not treat retrieval today as the historical retrieval time. Report gaps in coverage explicitly.

## Results

The 00 UTC GFS run served five 08 UTC issues. The 06 UTC run served the final noon issue. Atmospheric files and indexes covered all 1,118 native forecast marks in the six windows.

On the retained three-hour schedule, the narrowest margin between the latest source receipt and the issue was 50 minutes and 54 seconds on 19 November.

## Physics

An atmospheric forecast can force a heat balance only if its source existed by issue time.

## Prediction

Historical weather experiment only. No issued Sturgeon water forecast comparison or score change.

## Decision

Use the dated runs for a separate point extraction and check whether the spatial grid matches.

## Limitations

The local NWS archive lacked equivalent historical support. An object timestamp proves neither point extraction nor use by Sturgeon at issue.

This diagnostic uses only the six opened issues. No protected observations were opened.

## Reproduction

Run availability.py. Compare the issue clock with every retained source and index timestamp.

The replay guide lists source URLs and commands. The verification receipt covers ten reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-availability-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-availability-20261230.json)
