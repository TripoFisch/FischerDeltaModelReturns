# How should a numerical adapter preserve the distinct survey facts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-record-20261229.html) · USGS visit-level accounting · 2026-12-29 · completed

A source identifier and revision-aware archive preserve every measured channel and field record regardless of arrival order.

## Question

Can an opt-in record representation retain all channel features and field links without choosing one row by response order?

## Method

Exercise a portable research-only representation using immutable source IDs, station, visit, measurement, time, component identity and units. Replay every row forward, backward, permuted and split over overlapping pages. Test idempotence, archived change conflicts, duplicate IDs, omitted fields and revision ordering in synthetic cases. No edits to production storage or adapters.

## Measured

Keep the production path untouched. A representative record must never conflate a new observation with a revised body, discard a channel, or infer a downstream section from a site-wide rating summary alone.

## Results

All 2,066 channel records and 4,714 field records survive reversal, permutation, page overlap and full duplication. Distinct channels sharing a timestamp survive.

A synthetic later revision replaces only its own earlier body. The test blocks conflicting revisions, relocated identities and unknown revision order, and identifies six incomplete cases.

## Physics

Retaining separate channels preserves physical distinctions needed to interpret water balance.

## Prediction

The exercise checks preservation and consistency. Forecast effects require a separate model trial.

## Decision

Keep the prototype for a future storage review. The operating adapter and store are unchanged.

## Limitations

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.

The agency's river total may come from the same measured components and the field record can be revised. Supplied discharge and stage test the shape relations only. The operating store, model and forecasts remain unchanged.

## Reproduction

Use the offline replay in reproduce.md with both original input sets, then compare every regenerated file with evaluated.json.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-record-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-visits-record-20261229.json)
