# Is the apparent one-hour difference in the station feed, the archive or the tide reference?

Registered on December 29, 2026 UTC after the Port Chicago comparison
identified a one-hour summer change at Collinsville. No archived clock
or score will be changed by this test. Use the same six start and end
bounds. No protected dates or other validation period.

1. Compare raw CDEC event timestamps and exact reading identity between the
   CSV archive and the JSON service used by the model at CSE, MSL and NSL.
   Check sensors 1 for stage, 20 for NSL flow and 100 for conductivity
   where available. Compare conductivity with the earlier archived time
   series used for verification. Test zero and ±60-minute alignment over
   the common clock support, retaining missing or revised measurements.
   Group by station, sensor and start. Require at least 400 common rows,
   ≥95% identity at the proposed clock and ≥10 percentage points more
   exact matches than the alternative before inferring a consistent data
   label. Label identity alone does not establish physical UTC.
2. Compare the paired station identifiers CSE and CLL at Collinsville on
   available event or hourly upper-probe EC. Do not pool separate
   programs as one sensor. Prefer event records and use hourly only if
   absent. Compare differences at fixed shifts and independent 12.42-hour
   phase over all same-day records. Keep a missing result where support
   or timing is ambiguous. For support require at least 180 common slots
   per date. Assess at least two warm-clock and one standard-clock start.
   An observed shift alone cannot determine which program changed.
3. Check that the NOAA reference is truly UTC by comparing a sample in
   the August and November 2 windows to NOAA local standard time and
   local civil time for the same actual hour. Require the expected
   seven- or eight-hour conversion and identical six-minute values.
   Compare the measured NSL flow phase and stage separately to Port Chicago.
   If their seasonal jumps diverge by more than 30 minutes, never apply
   the stage conclusion to discharge. Compare river and marsh conductivity
   against the same reference by harmonic phase, without interpreting
   a seasonal change in transport as proof of a clock error.

These tests are retrospective. They diagnose time handling and source
differences. Independent evidence about delivery and sensor timestamp
standards would be required for a production change. No correction may be
chosen by minimizing Sturgeon or DSM2 residuals.
