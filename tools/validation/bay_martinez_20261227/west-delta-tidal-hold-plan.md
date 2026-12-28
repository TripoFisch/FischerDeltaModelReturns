# Which Delta stations benefit from remembering the previous tide?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Are the western Delta misses also visible when a simple tidal boundary predictor is applied directly to each gauge?

Use the four archived December groups already scored in match.py. For MAL, PCT, MRZ, CLL and EMM reconstruct a measured-only history from unique earlier measurement times contained in those scored rows. Keep no forecasts in the history. Stop on conflicting reading values. With seven days of hourly coverage through the last known hour at least one full hour before each issue, forecast to the actual observation second. Require 90% hourly coverage, no gap over six hours and no interpolation past the last reading. Pair with aligned Sturgeon and DSM2, holding that reading, mean of the preceding 25 hourly slots, previous lunar-day repeat, and M2/K1 as in the Martinez trial.

Compare RMSE on common targets through 119 nominal hours, split into 6–23, 24–47 and 48–119 hour targets, by station and by cohort. Record eligibility, subhourly offsets and coverage without adding zeroes for unsupported days. Treat all five as diagnostics, with no stationwise selection or solver change.

These retrospective readings were assembled later. Individual availability as of each issue is unknown. Use no history that includes any measured timestamp later than the declared cutoff. No claims against the operational holding baseline, no future observations used as forecasts. Preserve the December forward task unchanged.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
