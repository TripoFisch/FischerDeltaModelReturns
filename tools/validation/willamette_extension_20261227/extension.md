# Will a weather-driven extension improve day 14 at Newberg?

27 December 2026 UTC on `da5cd9c48fcc55d40393c8d88c4f4413dddd9913`. The
[identity and timing checks](protocol.md) passed with the [river
links](route.md). The [earlier translation](../river_forcing_20261227/travel.md)
ends with a constant flow near day ten. Its historical results
are already known. Register before extracting any historical
NWM extension values, with no changes to the sealed prospective
test, routing, driver selection or delays. Check one alternative.

Use all ten December 4–13 starts and all 951 Newberg pairs in the
prior record. Split the first six and final four exactly as before.
Reproduce the released forecast, held reading and prior bulletin
translation at bulletin ages of one and six hours. Score the
identical times. Use the last six-hour NWM cycle at least 18 hours
before each origin. Require all four long-range members from
that one cycle. Use only the forecast reaches for Salem and
McMinnville. Reject stale identifiers, missing values, wrong
times, units, incomplete members, or files last modified later
than six hours before origin. Verify byte ranges, modification
time and entity tags. No cycles selected by performance.

Up to each upstream bulletin's last time leave its forecast alone.
After that add the change in ensemble mean since that time,
linearly interpolated at the same lagged driver times. Floor
extended upstream flow at zero. Use the original translation
and zero floor at Newberg. On any gap retain the original
unextended trial for that start. Require nine complete starts
and at least three per split to interpret. The files are archived
inputs, not a historical operational Sturgeon issue. Use no new
measurements. The Newberg NWM reach lacks verified gauge identity.
Do not use its forecast or score any competitor victory.

Report every day from publication, the previous bands, counts,
bias, empirical 10th and 90th percentiles of signed errors,
per-start RMSE and deteriorations. Require at least 5% lower
RMSE on days 11–14 versus each control separately in each split,
and on day 14 pooled, at both age rules. Also require improvement
over the unextended trial on days 11–14 for more than half the
starts at each age, no day more than 5% worse than the unextended
trial, and exact agreement before either extension begins.
Stop on failure. A pass warrants an independent test only.
No tuning, release, prospective change or use of protected data.
