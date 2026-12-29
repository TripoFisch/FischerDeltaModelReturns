# Which whole-river field readings accompany the channel surveys?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-source-20261229.html) · USGS visit-level accounting · 2026-12-29 · completed

Thirty public station records supply an exact check on how USGS grouped 2,066 measured channels.

## Question

Can we retrieve published discharge and water level at the same visits without mixing in continuous readings?

## Method

Seal the station list, exact earlier archive hashes and all HTTPS queries before retrieval. Request public USGS field measurements for 2017 through 2024 at the 30 sites with channel records. Count status, omitted stations, pagination, timestamps, parameter codes, units, flags, series revisions and duplicate identities. Use at most 35 calls total including retries. Do not retry after a rate limit.

## Measured

Support must include exact station and field-visit identity, bounded record dates, compatible units, complete pagination and immutable receipts. Retain unsatisfied checks and source omissions.

## Results

All 30 field requests succeeded on the first attempt. The 4,714 observations from 2017–24 include 2,036 discharges in cubic feet per second and 2,625 gauge heights in feet.

USGS marked 33 discharges and 694 heights provisional across the collection. Of the 2,036 field discharges, 526 were rated poor.

## Physics

These records distinguish component flow, whole-river flow and water height. Each may describe a different aspect of the same measurement.

## Prediction

The reports contain revisions up to December 2026 and cannot establish which measurements were available when a forecast began.

## Decision

Keep the archival checks and provisional flags separate from prediction inputs.

## Limitations

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.

The agency's river total may come from the same measured components and the field record can be revised. Supplied discharge and stage test the shape relations only. The operating store, model and forecasts remain unchanged.

## Reproduction

Use the offline replay in reproduce.md with both original input sets, then compare every regenerated file with evaluated.json.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-visits-source-20261229.json)
