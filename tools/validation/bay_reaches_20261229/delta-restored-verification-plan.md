# Can the missing November gauges judge an unchanged earlier prediction?

Registered December 29, 2026 UTC before evaluation.

The Nov 19 snapshot has no series for 18 of the 43 mapped stations. Can independent verification recover some of them without leaking information into the model?

Keep the last sparse-case forecasts and original ratings byte-identical. Use the later frozen Dec 4 package for verification only, keyed by source, site, parameter, unit and UTC at exact quarter hours strictly after the original launch, up to 332 hours. Preserve every originally recorded reading. Compare overlapping values and report conflicts, newly covered station periods and the measured errors on the additional support separately. Never invent a hold value for a station unavailable at issue. Keep results separate from the official six-period mean. Where needed compare with raw public CDEC JSON retrieved separately under the same steps.

Require an explicit uncertainty flag for provisional revisions, 24 valid readings, aligned units and timestamps, no new input to forecasts and no movement of original records. Only promote a verification procedure after independent timestamp checks. No forecast promotion from changing the score mask.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.
