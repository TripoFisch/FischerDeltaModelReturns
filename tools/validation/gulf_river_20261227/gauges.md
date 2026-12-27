# Which recent Gulf river readings can anchor a real forecast test?

27 December 2026 UTC at `e9276b787dab32a64798438127ec063095722b6a`. Register before checking
streamflow support and before matching any forecast errors. Use only
public USGS continuous discharge parameter 00060 from August 28 to
December 25, 2026 UTC at the three [linked NWM sites](nwm.md).
No temperatures, protected outcomes or other stations. The goal is
to check age and availability at the actual measurement location.
Do not use other sites' values to replace missing measurements.

Set eight initialization times at 00 UTC on September 1 and 15,
October 1 and 15, November 1 and 15 and December 1 and 11. Check
the following 14 exact 00 UTC flow readings, one on each day.
Use an individual series at each station with the gauge identifier
and units verified, no level conversion or interpolation. Keep only
unqualified provisional or approved readings with a numeric value.
Flag negative flow and report omissions. Require unambiguous times
and no duplicate timestamps. Record URL, row counts, SHA-256 and
source modification times. A current archive does not prove original
arrival or strictly rule out earlier versions of a reading.

For a held control require the most recent exact-hour reading
at least two hours and no more than 12 hours old with source version
no later than initialization. Repeat at six hours minimum. Require
an additional reading exactly 24 hours before each start reading,
also available at initialization, to test recent changes. For
upstream routing also check the availability of twelve hours of
prior changes, requiring at least ten hours in that window. Score
nothing here. Each station requires six starts on at least three
months with both held controls, changes and complete targets.
For routing require the same on both ends. Defer any archived
comparison until gauge coverage and the archive reconstruction
both pass. No public model change.
