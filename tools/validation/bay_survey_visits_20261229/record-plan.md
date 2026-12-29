# How should a numerical adapter preserve the distinct survey facts?

Registered December 29, 2026 UTC before evaluating this experiment.

Can an opt-in record representation retain all channel features and field links without choosing one row by response order?

Exercise a portable research-only representation using immutable source IDs, station, visit, measurement, time, component identity and units. Replay every row forward, backward, permuted and split over overlapping pages. Test idempotence, archived change conflicts, duplicate IDs, omitted fields and revision ordering in synthetic cases. No edits to production storage or adapters.

Keep the production path untouched. A representative record must never conflate a new observation with a revised body, discard a channel, or infer a downstream section from a site-wide rating summary alone.

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.
