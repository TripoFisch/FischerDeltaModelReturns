# Does the longer upstream forecast help through the other seasons?

Registered 27 December UTC at `d3c7d7a58e553bc375a945265d0a8a873b2ec40d` after the
[coverage-only screen](availability.md), before retrieving new
ensemble members or calculating errors. Retain all ten
[preselected windows](windows.json) starting between June 2 and
November 15, 2026. Five per block, none overlapping the December
development events. Stop at November 30. Use the 540 available
six-hour measurements, without interpolating targets. If the sum
differs, verify against the saved coverage table and use all of it.

Repeat the [original extension](../willamette_extension_20261227/extension.md)
without changing the flows, lags, upstream clocks, interpolation,
cycle selection or cutoff. Require both sources, all members and
NWM archive modification at least six hours before start. On
missing guidance retain the two-bulletin estimate. Verify original
gauge versions. Use a two-hour minimum age of observations with
the one-hour minimum bulletin age. In a second test use six hours
for each. Compare with the same held reading and the unextended
translation. The ten tests have no issued Sturgeon or verified
downstream competitor at matching clocks. Do not impute either
or use any December or sealed measurements.

Report all days, splits, previous bands, individual starts,
counts, bias and empirical 10th and 90th percentiles of signed
error in m³/s with each gate. Require at least nine full source
sets and at least three in each block. At both delays require at
least 5% lower RMSE than the held reading and the two bulletins
on days 11–14 in each block separately and on pooled day 14.
Require better days 11–14 than the two bulletins on a majority
of starts, no day more than 5% worse than that control and no
change before extension. A pass warrants testing prospectively.
A failure rules out general adoption. Report any losses on every
comparison. No second choice of inputs or tuning.
