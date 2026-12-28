# Are river thermometers compared at their real positions?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Can a station between cell centres falsely correct a perfectly resolved temperature gradient by comparing to the next downstream sample?

Use analytic linear river profiles, a nonuniform grid and gauges upstream, downstream and between samples. Compare selecting the next centre with linear interpolation in distance, clamping beyond the sampled reach. Exercise the same observation operator in corrections and validation. Test zero innovation on a perfect profile, positive and negative gradients and known constant offsets. Include cells with only one centre.

Require exact gradients and known offsets to floating point tolerance, unchanged on-centre checks, identical fallback without readings and no invalid values. Confirm tests in this and other regions. Do not retune the one-day relaxation time.

Pure observation-operator test on manufactured solutions. No forecast accuracy claim, no adjustment to thermometer readings, independent holdouts or public history. Accept local implementation only for verified interpolation errors.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
