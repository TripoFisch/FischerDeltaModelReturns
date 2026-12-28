# Does a tidal snapshot leak into Freeport’s daily river input?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader and corrected pool accounting. Source and input hashes accompany the results.

Can the model create a freshwater pulse at the start of a forecast even when the mean discharge is constant?

Test the existing 25-hour Freeport input path on a stationary 25-hour tide with a constant mean forecast. Sweep issue phase. Test an unchanged river, a tide with no forecast, a real mean ramp, and an untidally averaged control. Inspect whether the final full mean window is included. Test anchoring the join to a complete observed mean before combining with a mean-flow forecast.

Check the mean, phase-dependent false flow, volume over the first two days, end support and known mean changes. Compare across synthetic phases and frozen November Freeport observations, using existing data at each cut only. The November no-forecast comparator is the following observed tidal mean at the same station.

Require a reproducible failing invariant, essentially zero constant-signal artifact after repair, no invented support across gaps, and no change to raw non-tidal joins. Only fix a forecast assumption if its input semantics are verified. Do not infer that the known fork deficit is solved. Real forecast promotion requires matching issued series and a separate repeat.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
