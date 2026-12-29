# Which whole-river field readings accompany the channel surveys?

Registered December 29, 2026 UTC before evaluating this experiment.

Can we retrieve published discharge and water level at the same visits without mixing in continuous readings?

Seal the station list, exact earlier archive hashes and all HTTPS queries before retrieval. Request public USGS field measurements for 2017 through 2024 at the 30 sites with channel records. Count status, omitted stations, pagination, timestamps, parameter codes, units, flags, series revisions and duplicate identities. Use at most 35 calls total including retries. Do not retry after a rate limit.

Support must include exact station and field-visit identity, bounded record dates, compatible units, complete pagination and immutable receipts. Retain unsatisfied checks and source omissions.

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.
