# How sensitive are the reported results to stale and missing gauges?

Registered December 29, 2026 UTC before evaluation.

Reporting gaps and low observation counts can give a handful of tidal peaks the weight of a complete forecast. Is that affecting the ranking?

On the six fixed verification windows, compare all eligible station periods with half-hour-bin or tidal-cycle coverage criteria, 75% quarter-hour coverage and an even-by-day summary. Include eligible exclusions, gross paired hold error, station-first, period-first and median relative skill. Count constant flat segments and isolated jumps that reverse in the next reading, with and without those suspect times. Use a robust local scale and report the effect without declaring the instrument wrong.

Keep the original 24-reading rule as the primary outcome. Never discard values because their disagreement with the model is large. Any alternative weight or filter remains a sensitivity only. Report missing support and repeated observations explicitly.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.
