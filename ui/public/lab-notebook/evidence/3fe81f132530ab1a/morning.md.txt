# Does the harbor temperature correction work from a morning cutoff?

27 December 2026 UTC on `7f5a3a1ccf79411e114f0e226b02d141c2c3f7b2` after the [23 UTC
test](recent.md). The Battery and Sandy Hook passed that development
test. Bergen lacked spring data and failed the late reporting autumn
comparison. Leave Bergen out. Before a prospective check from this
morning's readings, test the actual local morning timing. Change
only the input cutoff, moving it nine hours earlier to 14 UTC
(09:00 Eastern standard time). The first complete UTC date still
begins at midnight, ten hours later.

Repeat the [original comparisons](recent.md), including all acceptance
conditions, jointly on the two previously qualifying thermometers,
with separate decisions for each. Shift both training and replay
inputs to 12 UTC or 08 UTC for the two and six hour delays. Recompute
the original fit and every control. Check the last observation and
all 72 hours relative to the new cutoff. No reusing the previous
23 UTC coefficients. Preserve the 2010–19 fitting years, 2021–25
weekly development dates, matched starts, missingness rules and
next 14 UTC dates. No use of 2026 outcomes or future readings.
Report historical spread and rating errors. A pass earns only a
separate prospective test of temperatures. No catch forecast or
operational change. Any actual capture must state receipt time and
when the file was written, even if later than the input cutoff.
