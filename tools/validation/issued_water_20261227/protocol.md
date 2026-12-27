# Did the scheduled issues contain the intended water and habitat fields?

Registered December 27, 2026 UTC after deployment, before opening new
issue files. The [delivery check](../field_release_20261227/README.md)
used earlier issues only. Test the first snapshot available for each
region with the new code and region fingerprints during this check.
Retain each qualifying snapshot even if another one appears later.
End at 15:00 UTC December 27. No manual forecast, archive mutation,
sealed forecast, measurement or external verification is part of
this test.

Compare the new issue with the old [salinity](../network_salt_units_20261227/issued.json),
[river](../network_weather_20261227/inventory.json) and
[habitat](../field_release_20261227/chrome.json) publications. The
two sets are different cycles. They can show input delivery only.
Read the nine current pointers, using Sturgeon's own Bay–Delta variant.
Resolve each once per snapshot. Require the code and region fingerprints
computed by the deployed runner at `cbefe667bea525a1cdcd551303cfdfd1941287a6`.
Record issue times and SHA-256 hashes, including the observations of
missing data. A stale cycle must be retried, never relabelled.

* For the three corrected estuaries inspect salinity in the first
  available tidal quality frame at or just before issue. Require all
  cells finite, unit psu, no negative values below −0.0001 and none
  above the specified maximum plus 0.0001. As a gross scale check,
  require a maximum above 1 in Humboldt and the Bosporus, and above
  0.1 in the river-dominated Mississippi–Atchafalaya. Compare these
  to the preceding published scale. Report missing support separately.
* Inspect the entire 48-hour Golden Horn forecast. Require 192 finite
  quarter-hourly inputs, a positive minimum and a runoff assumption
  at the correct junction. Leave Venice unchanged. No rainfall or
  discharge observation is a substitute for the saved issue.
* Require 8 of 9 regions to provide matching habitat reports and
  the Rhine–Meuse to have no report. Require every open target day
  lacking a score to have a null feeding score with the unavailable
  state. Require closures to remain closed, numeric scores to remain
  numeric and no protected fish to gain a feeding rating. A missing
  case type gives no evidence about it. Record counts per region.

If a condition fails, isolate the failing stage before proposing any
change. Do not infer accuracy, improved catches, a persistence result
or a model comparison. The initial magnitudes are checks on units,
not physical performance targets.
