# Does a one-time salinity update change the Emmaton tide or only the background level?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

How much of the local change between free and initialized records is in the within-day oscillation, and does it outlast the first week?

Compare the free and initialized signals at the reference and exact map locations on matched days at Emmaton, Antioch and Port Chicago. Split their pointwise difference into a daily mean and within-day deviations. Compare early and late week and the original lead groups. Use the original observations only for verification.

Report RMS and share of squared change from daily means and within-day variation, signed mean, and daily and within-day error before and after. A persistent change to tidal variation would require within-day deviations to explain over half the squared change in week two in at least three events with RMS change above 10 µS/cm. Highlight any daily gain accompanied by worse within-day skill.

Use the four already open development events in bay_antioch_20261227 and reproduce their controls first. September 3, October 3 and November 2, 2026 are 336 hour conditional hindcasts with some future river inputs. November 19, 2026 starts at 12 UTC, uses archived inputs subject to revision and has 332 hours. Repeat the two 53-file integrity checks before and after. Require exact 553-channel water and control predictions, mass ledgers and held stations with an unaccounted fraction under one part per million. No comparison gauge in the update. Keep the same 48 paired quarter hours per day and six-hour maximum age for the pre-issue reading. Preserve absent comparisons. No same-time DSM2 run has been identified for all four events with this operator and this water. Retain the DSM2 reference output in the region. Never use measured skill to select a location or replace the reference or a published comparison. No changes to the issued or protected runs.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
