# Can a thermometer leak into its own withheld test?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Does a station used for initial conditions influence its own leave-one-out thermal check, and is the correction robust to a caller supplying future readings?

Inject a known departure only at the first sample and exclude that thermometer from the station information supplied to a repeat of the calculation. Compare reported leave-one-out error to the independently initialized replay. Also insert a large observation after issue, retaining all known prior temperatures, upstream boundary and weather. Require pre-issue and forecast predictions to be invariant to that forbidden observation.

Measure left-out RMS and bias against independent omission, future-value sensitivity, and cost of recalculating the historical portion only when initialization differs. Verify unchanged predictions on already truncated inputs and existing river publication tests.

The release temperature remains a prescribed boundary in every trial, even if observed at a station also used in correction. This is a conditional exclusion test and must say so. No real forecast skill claims. Accept local repairs for reproducible information leakage only. Stop if the correction-only forecast or unrelated transport changes.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
