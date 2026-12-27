# Can we reconstruct the actual 30-day river forecast from the archived members?

27 December 2026 UTC at `e9276b787dab32a64798438127ec063095722b6a`. The [reach inventory](nwm.md)
found an issued long-range mean and four members at all three river
reaches. The six-hour point was already in the past by retrieval.
Register before extracting any archived member values. No measurements
or scoring. Do not use temperatures or retrieve unrelated fields.

Use the 06 UTC December 27, 2026 cycle. Match the first, second,
day 14 and final six-hour streamflow targets (leads 6, 12, 336 and
720 hours). At all three exact reach identifiers match all four
individual members, then their equal mean, against the saved
NWPS flow product. Also check December 10 at 00 UTC, first lead
and member only, to test the older archive layout and timing.
Check existence, file reference time, target time, unit conversion,
variable and fill metadata, location IDs and original source times.
Allow a difference at most the greater of 1 ft³/s and 0.01% per
matched value, allowing for stored precision. Verify independent
file hashes and record retrieval dates. Check which targets were
actually future at delivery. Look for missing, contradictory or
duplicate identifiers. Require all reference samples to match and
an explicit issue timestamp before planning a historical comparison.
Document any delivery delay. Exclude early hours already elapsed
at publication from any future tests. A header or a successful
reconstruction says nothing about accuracy.
