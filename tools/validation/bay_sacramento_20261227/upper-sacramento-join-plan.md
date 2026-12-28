# Does joining the river forecast to the last reading help?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

At the three main-stem Sacramento gauges does the existing one-day handoff from observation to CNRFC improve accuracy?

Use the published river forcing path at its 900-second clock, with no observations past issue, the configured one-day blend, and only the archived issue from the three-site forecast experiment. Reconstruct the forcing at the stations only. Check the in-memory store and adapter against a direct independent calculation of the joins. Compare at common native hours with unshifted CNRFC and the one-hour freshness hold. If model input histories lack an observation at issue, report the actual age. Explicitly check invariance to later observations.

Report initial mismatch, exact routing input at 1, 6, 12, 24 and 48 hours, daily RMS, bias, absolute error, integrated volume change and any gaps. Report each gauge individually. Highlight losses. Require non-inferior overall RMS through hour 24 at all three sites to recommend further study of this join. No fitting of a decay time.

Use only the existing Upper Sacramento zip fixture for the November 24, 2026 18 UTC CNRFC issue and the published region's configured stations. Gauge measurements must come from the local nov19-frozen historical study package, via read-only immutable SQLite. Confirm all 53 hashes before and after reading. Bound the study from seven days before that issue through December 3 at 08 UTC, the end of the open storm case. Require discharge in m³/s and correct station identity. Never fill verification gaps or infer issue-time availability from the measurement clock. Historical gauges may have later revisions. This is one forecast and a reconstructed handoff. No claim on a new as-issued Sturgeon forecast, independent replication, lower Sacramento or Feather provider performance. Leave all public and protected work alone.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
