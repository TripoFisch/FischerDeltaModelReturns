# Can two complete tides meet at the Freeport boundary?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader and corrected pool accounting. Source and input hashes accompany the results.

Can a join between complete observed and forecast mean flows prevent a tide leaking into freshwater while preserving a true trend?

Retain only complete-window time spans on each side of issue. Use the existing minimum sample fraction within the measured history, require contiguous forecast support, and interpolate between adjacent supported 25-hour mean centres across the join. Never take future observations. Compare providers with no tide and with the same tide, along with an ongoing linear trend and a changing forecast.

Use the original 25-phase constant tests and a synthetic continuous ramp. Check identity through the supported linear portion, no tidal contamination, rejected short or gappy forecasts and unchanged unrelated raw forecasts. Report the first and last represented centres and peak phase error.

Only screen the interpolation for the configured mean-flow boundary. No claim about actual FPOC1 forecast skill without native forecasts. Preserve the existing operational provider branch unless native forecast semantics and real comparisons can be established. A no-forecast hold and the last complete running window may be repaired independently with failing and passing regressions.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
