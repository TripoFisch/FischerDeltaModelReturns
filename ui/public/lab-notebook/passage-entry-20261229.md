# How far should a parcel enter the Bay during slack water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-entry-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Limiting placement to the distance the section could carry a parcel in 7.5 seconds resolved the remaining sign error with full-precision locations.

## Question

Can we keep the same physical opening while respecting very small displacements and preventing an artificial leap across a weak flow?

## Method

The later hours gave one wrong sign at the usual release point on channel 464 but no wrong-direction profile on any face after the depth correction. Retain this failure. Use all previously opened whole-hour cases as exploratory evidence. Use no observations or new periods. Reuse the uniform depth-transport correction. Freeze two separate alternatives before checking any intermediate quarter hours.

First preserve the axis intersection but enter one hundredth of the original normal offset into the supporting wet triangle. This is a geometric near-edge limit. Project the stored launch point to the face along its normal first. Second move by at most what the imposed section-mean discharge could carry during half of a 15 second step. Cap the distance at the original normal setback and use a numerical floor of one millimetre. Preserve the contact that controls nearest return and the original tagged boundary. Change only the first placement for this offline test.

Check raw inside tests, loss of containment at the original 0.1 m serialization, interior current direction for both exact and rounded triangles, signed speed and displacement at the one prior failure. Verify old crossing assignment and account for any unsupported point. A representation that only works at full precision would need runtime geometry rather than a rounded static point.

## Measured

Require no wrong sign and no outside launch or nearest-contact change at full precision. Prefer the displacement-limited option if it passes and separately retain the near-edge contrast. Keep any original precision or rounding failure explicit. Do not modify the prescribed currents around a launch simply to enforce its sign.

## Results

Across 151 hourly states, all 906 corrected directions per grid passed with the adaptive entry. The original geometric axis and fixed 1% distance each retained one failure on the exact grid.

At hour 37 on 464 the original normal offset was 0.329 m. An offset at the one-millimetre floor changed the corrected outward velocity from −0.000258 to +0.000000374 m/s, the imposed direction.

Rounding the computed locations to 0.1 m put 60 of 906 outside the original wet support. It put 55 outside on each alternate mesh. At unrounded entry precision the prior recipient remained the nearest crossing everywhere.

## Physics

A fixed inward nudge can exceed the short-step transport distance around slack water. Positions very close to an edge must be reconstructed against the actual runtime triangle.

## Prediction

All hourly inputs were already inspected. Near-slack speeds are below any practical observational discrimination here.

## Decision

Freeze the distance-limited option for finer temporal checks. Reject writing these positions to a static decimetre table.

## Limitations

A weak net current does not guarantee flow is unidirectional near a bank. These tests judge consistency with a prescribed inlet, not what a natural recirculation does.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Freeze the distance-limited option for finer temporal checks. Reject writing these positions to a static decimetre table.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-entry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-entry-20261229.json)
