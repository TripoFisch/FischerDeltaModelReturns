# Does a two-ended handoff conserve oscillating flow and dissolved mass?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-balance-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The proposed exchange identities conserved two dyes and water under synthetic flow, including reversal.

## Question

When a supported route gains a neutral node, does its two-sided exchange balance under reversal and discharge gradients?

## Method

Test only copied island-passage geometry. For each parent, linearly interpolate its end discharges at a neutral internal coordinate, then apply the current production formula to both child cuts. Compare signed quantities at their original parent coordinates. Test steady, positive, negative, pulse, slack, phase-shifted and reversing fields, including nonzero discharge gradient. Include nearly balanced cases. Preserve a signed reference with upstream and downstream labels reversed.

Integrate changing water volume by exact finite-volume accounting. Start a conservative dissolved scalar on each side in separate tests. At the neutral join use one shared upwind flux and transfer the same mass with opposite signs. Compare a fixed spatial partition with the join represented twice but no storage at the join to an unsplit evaluation on exactly those cells. Check external storage against signed volume imported or exported. Repeat at doubled time resolution and include an intentionally missing return as a diagnostic positive control. Never infer total outflow from just one end.

## Measured

Require balance residual below 10⁻⁹ relative for water and tracer, no negative storage or dissolved mass, matching child and parent exchange on all tests and nonzero failure on a deliberately missing return. A geometric candidate must still pass the separate contact tests. This tests the proposed interface identities only. No field or production claim.

## Results

Seven prescribed flow cases covered both directions and 162 geometric configurations at two time steps. The largest relative balance residual was below 9.51 × 10⁻¹³.

All volumes stayed positive and dissolved masses nonnegative. Omitting a return produced a measurable failure under every nonzero case.

## Physics

A single internal exchange shared by both child volumes balances exactly up to roundoff. The engine’s random dispersion is a separate physical question.

## Prediction

No independent salt, flow or timing improvement was measured.

## Decision

Keep these synthetic identities as regression controls only. The engine must also preserve dispersion.

## Limitations

Mixing, settling, residence time, interacting Bay pressure, and sediment-bound parcels require their own checks. The synthetic finite-volume equivalence test cannot certify an unmodified engine using new inputs.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep these synthetic identities as regression controls only. The engine must also preserve dispersion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-balance-20261229.json)
