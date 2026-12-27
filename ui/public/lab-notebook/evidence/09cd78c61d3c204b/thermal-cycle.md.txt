# River heat and the last daily cycle · December 27 UTC

The existing river heat calculation moves toward station readings and
relaxes the temperature correction with a one-day time scale. Can we carry
a measured daily cycle into a forecast without freezing a single warm or
cold reading? Compare all four complete upstream temperature records. This
is an exploratory point forecast. It cannot change fish rules or production.

Re-use the original archive, issue and measurement matching rules in
[the shared study](shared.md). Take the first eligible issue per UTC
date per site within November 27 06:00 to December 13 06:00 UTC with all
14 forecast days, a captured persistence value and a valid snapshot.
Check the observation and ingestion times against the archived origin
and capture, check the snapshot hash, and reject missing evidence. Use
the most recent measurement at the same UTC hour as each target in the
last 24 hours, with a 30-minute tolerance, repeated daily. Fall back to
the captured last value for missing hours. Count these fallbacks. The
candidate adds the measured departure from the issued water temperature
at the same hour in the first forecast day to each issued target, with a
48-hour e-folding time from publication. This preserves predicted warming
and cooling trends and lets local corrections fade. Use only values in
the original forecast and the measurement snapshot. Compare the published
field, the captured last value, daily repetition alone and the candidate.
No tuning or external weather updates.

Report RMSE by gauge and bands 1, 2–5, 6–10, 11–14 days. Reserve the last
third of UTC issue dates per gauge (rounded up) as a chronological check.
These overlap and were included in the parent audit, so they cannot be
independent evidence. Advance to a fresh prospective trial only with at
least three dates in each part, a median reduction of at least 5% against
the published model in both early bands on both splits, lower error than
the last reading at a majority of gauges in both early bands in the later
split, and no gauge-band more than 5% worse in either split. If it fails,
keep the current model. Do not equate this test with measured catches.
