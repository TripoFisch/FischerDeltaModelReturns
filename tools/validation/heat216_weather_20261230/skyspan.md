# Does the weather archive cover every hour of each fourteen-day water forecast?

Registered 2026-12-30T17:01:30.653889+00:00.

How much of the apparent 14-day lead has actual meteorology issued before the water model runs, and where does the present input clock rely on repetition or extrapolation?

A weather cycle can be earlier than model launch while its valid forecast ends early. Grid support and release time are separate issues. Air and wind can come from a weather model even when humidity and clouds follow earlier measured cycles. Each distinction changes how confidently to interpret late temperatures.

Inspect only the seven registered weather sets, original manifest receipts and loading code. Pin the source digest, meteorological cycle, model issue, cadence, first and last usable forecast times, recorded file availability if present, field coverage and actual application in the chosen archived water calculation. Count total and final-day thermal inputs without a later weather point, including any unsupported endpoint extension. Separate native forecast support from interpolation, repeated cycles and documented launch adjustments. Verify the end and truncation against the previously scored arrays and the number of temperature pairs at each lead. Label evidence of retrieval separately from timestamp eligibility. Report whether 336 hours are supported and the correct lead denominator for every date. Verify the operational source-selection code separately without accessing any current observations. No new weather acquisition or changes to earlier scores.

See [shared controls and decision criteria](design.md).
