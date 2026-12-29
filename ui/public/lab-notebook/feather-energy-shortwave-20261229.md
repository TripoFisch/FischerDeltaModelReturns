# Do archived weather forecasts contain the incoming solar energy at the river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-shortwave-20261229.html) · Feather heat · 2026-12-29 · completed

Eleven of twelve planned launches had a complete set of issued solar forecasts.

## Question

Air temperature is a proxy for heating. Can we recover the actual forecast of surface shortwave radiation for the same 14-day windows?

## Method

Probe dated NOAA GEFS c00 indexes for the archived half-degree fields. Require the retained issued-air clock, only six-hour surface downward shortwave means and matching valid and reference times. Preserve HTTP modification dates, byte ranges, GRIB identifiers, station interpolation and field hashes. Limit downloads to individual GRIB records, up to 80 MB of new fields. Keep any unsupported launches visible. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

No substitution from later cycles or observed sunshine. Require complete 14-day matching, documented units, clock tests, no use of newer data after launch, and reproducible source dates. No prediction verdict from an archive check.

## Results

We verified 45 six-hour surface fields per complete launch. The fixed 80 MB field limit stopped retrieval at 79,879,620 bytes.

Only two of the 45 fields for August 31, 2026 fit. We omitted that launch from the two radiation tests and retained its original air and water checks.

## Physics

Archived atmospheric fields resolve weather across the region. They cannot resolve shade or the width of a bend.

## Prediction

This establishes availability and timing. Prediction tests are reported separately.

## Decision

Retain the supplied fields and the unsupported case without a substitute issue.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-shortwave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-shortwave-20261229.json)
