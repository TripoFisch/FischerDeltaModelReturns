# Diagnostics set before opening the error decomposition

Flag a single isolated excursion only when both immediate neighbors exist,
the two changes reverse direction, the difference between neighbors is at
most a quarter of the smaller change, and both changes exceed six times
the median absolute quarter-hour change within the period. Use a 1 µS/cm
minimum for this scale to handle tied values. Repeat with factors four
and ten. These are sensitivity checks only and cannot identify a faulty
meter. No score omits observations by default.

Use the five-day and complete horizons, the same dense periods as the
phase trial, and the original comparator masks. Show errors in the slow
component both as pooled squared error fractions and as medians of
individual record fractions. Keep phase diagnostics strictly in the
common interior of complete 25-hour periods. Do not subtract a shifted
error from a total on a different support.
