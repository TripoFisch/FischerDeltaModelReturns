# Can we remove the delay in the water temperature estimate?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Does anchoring daily and tidal changes to the latest measurement help more than anchoring to yesterday’s mean?

Repeat the earlier seven-day fit with intercept, linear slope and M2 and 24-hour terms. Forecast the last measured temperature plus the change in the two oscillatory terms since that actual measurement. Do not forecast the fitted trend or apply a historical range limit. A water body cooling below yesterday’s range can still have a daily cycle.

Compare with the exact runner 25-hour hold and last reading on all six temperature inputs. Select on a full first day across every daily issue from 19 November 12 UTC through the last complete 24-hour block before December 3 08. Also inspect 48, 72 and 120 hours cumulatively where available and the full first 332 hours.

Use the same frozen section-inputs.npz from nov19-frozen and previously registered 75% training and target hour coverage, two-hour recency, actual clocks and issue-only cutoffs. Each site and issue has one vote in MAE and mean squared error. Require both scores better than both baselines over the first day and no site losing over 5% MAE to persistence on that horizon. Require at least four sites each with eight daily starts. Treat overlapping windows and the original November weather system as dependent. No matched competitor archive. Only an independent replication can support adoption.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
