# Counting occupied time at each salinity gauge

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Can an individual gauge cover a tidal day fairly even when other gauges record more often?

Compare the original conductivity initialization with a change only to the minimum coverage rule. Count occupied hours on each gauge separately over the last 25 hours through origin. Require the configured minimum fraction, keep the original sample means, innovation caps, base, gain, and all other inputs. Compare against the previous hourly-weighted trial and holding a reading at most six hours old. Test mixed cadence, bursts, sparse and future-only data.

Use all 112 withheld gauge-days from each September 3, October 3 and November 2 conditional replay and the same 58 from November 19, 2026. Report daily mean absolute error in µS/cm by case, withheld site, days 1–2, 3–5, 6–10, 11–14 and day 14. Require identical water, free predictions and preanalysis state, no missing pairs, and absolute mass residual fraction below one part per million.

Run guest using the original frozen-20261204 and nov19-frozen packages, same issue times and bounds as bay_seasons_20261227. Store checksums and copied scoring evidence. Future gauge values only for scoring. Keep a candidate for prospective study only if coverage is cadence-independent, pooled error improves, no individual seasonal event worsens, and no site or lead group regresses over 5 percent. No live use from reused cases. Only use a matching external model if present.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
