# Can hourly salt gauges contribute without giving dense gauges more weight?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

The current initializer measures each gauge against the combined observation clock. Does dividing the same tidal day into equal hourly intervals remove dependence on the reporting rate of unrelated stations?

Trial only. Within each of the preceding 25 right-closed hours, average model and observations at the exact common times for each individual gauge. Weight each occupied hour equally. Require the existing minimum coverage fraction of the full 25 hours. Preserve station placement, simultaneous measurement matching, error covariance, innovation limits and observation cutoff. Check dense, sparse, clustered, missing and staggered readings. Apply once at issue to the same November 19 12 UTC storm as the previous audit.

Compare against the archived free branch, original initialized solver and supported six-hour hold on identical daily means. Count used stations, station-day MAE and bias for all eight withheld sites with missing support explicit, lead groups 1–2, 3–5, 6–10, 11–14 and partial last day. Check EC-volume closure and hash identity of the unmodified water, free solver and input observations.

Freeze the pre-existing sparse November snapshot, 21-day own solver window and issue-time cutoff. Hourly grouping resolves a 12-hour tide without extrapolating missing values. No gap filling. No access to later targets for analysis. Require identical coverage, improved aggregate held-out MAE, no individual site or lead-group worsening over 5 percent, closure within 0.0001 percent of content and separate events before operational selection. Reject or keep as research otherwise. Never enable assimilation automatically.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
