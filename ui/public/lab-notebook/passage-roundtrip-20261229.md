# Can a parcel actually get through the slough and back?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-roundtrip-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Both continuous-channel representations routed all 144 connected trips correctly. Every steady trip sampled at five minutes failed the timing rule.

## Question

Which of the two continuous-channel representations passes both ways between the real Bay shoreline and the native network engine?

## Method

Run the unmodified Rust Region, MeshTracer and NetworkTracer in an offline temporary build. Keep both original proposals. One uses endpoints at handoff junctions, the other uses zero-network-length cuts on separate interface elements. Neither subdivides the submerged branch. Control is the historical unrepresented passage. Preserve old contact coordinates and include them in nearest-return tests. Any attempted wrong branch fails.

Use the mapped edge, triangle neighbors and launch at each end of the three qualified original-grid branches. A local patch may be used provided it reproduces these triangles and does not affect the first contact or exit. Seed a single conservative parcel just inside each entrance. Test steady flow of 0.5 m/s in the branch and synthetic current normal to each entrance. Match through-flow at both wet sections. Check both directions in forward and backtracking modes. Reverse the imposed current after the parcel has entered for a separate return test where supported. Track launch ownership, destination, elapsed transport, remaining mass and duplicate transfers.

Use native exchanges of 300 s and external calls at 60 and 15 s. Distinguish physical movement across one wet triangle from waiting for the receiving solver. An advective reference is the actual distance to the contacted edge over local entrance speed plus physical branch length over the given channel speed. A reverse trace follows the inverse velocity field. Keep intermediate observations and the two-direction comparison. A control with no added connection should not pass.

## Measured

Require the intended pathway on every supported deterministic forward and backward case, conservative mass within 10⁻⁹ per unit released, no unsupported or lost transfer and timing error within one exchange step plus one internal 60 s step. Report coarser clock effects even if within the limit. Keep isolated network success separate from full regional success.

## Results

The unconnected control blocked all 12 through-trips. In the unchanged Rust engine both junctions and endpoint cuts routed 72 of 72 attempts to their intended recipient, with zero mass discrepancy.

Both representations passed 60 of 72 cases when timing was included. The same 12 steady five-minute cases failed in each. All shorter-step and return-on-reversal cases met the original exchange-plus-one-minute allowance.

The complete original 8,429-node Bay grid retained every old contact as a routing sentinel. Synthetic local currents and section areas isolate tracer behavior.

## Physics

Preserving each physical branch as one continuous network path avoids a false dead end at its centre. Coarse handoffs introduce substantial elapsed-time error even with the destination right.

## Prediction

This controlled transport test cannot demonstrate field accuracy of either wiring or speed.

## Decision

Keep both representations under study. Require finer clock tests and a consistent discharge profile before attempting regional use.

## Limitations

These are controlled dissolved parcel paths, not a test of sediment, oil, fish, or observed salt flux. Browser rendering, region wiring and physical station validation would still be required.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep both representations under study. Require finer clock tests and a consistent discharge profile before attempting regional use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-roundtrip-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-roundtrip-20261229.json)
