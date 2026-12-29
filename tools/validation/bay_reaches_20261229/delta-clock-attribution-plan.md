# Which conductivity clocks feed the six replays?

Registered December 29, 2026 UTC before evaluation.

A daylight-saving discontinuity in some water-level archives may have been inherited by EC forecasts. Does the observation archive actually use those clocks?

Inspect ingestion code, package definitions and the identities of the 43 observed series. Use only existing six-period records and pre-issue histories. Catalogue CDEC versus other sources, handling of DST gaps and UTC datetimes, duplicates, provider unit and offset rules and the overlapping values confirmed against agency receipts. Verify excluded prediction data and station mapping. Compare the eight CDEC/QUAL pairs and 43-station EC bundle on common values.

Changing timestamps on a different quantity or API requires independent proof. Do not correct forecasts using peak timing or a good fit. Treat an unresolved timestamp as timing uncertainty, retain both directions for sensitivity, and quarantine any observation whose possible timestamps straddle the issue.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.
