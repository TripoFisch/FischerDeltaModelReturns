# Does a two-ended handoff conserve oscillating flow and dissolved mass?

When a supported route gains a neutral node, does its two-sided exchange balance under reversal and discharge gradients?

## Design

Test only copied island-passage geometry. For each parent, linearly interpolate its end discharges at a neutral internal coordinate, then apply the current production formula to both child cuts. Compare signed quantities at their original parent coordinates. Test steady, positive, negative, pulse, slack, phase-shifted and reversing fields, including nonzero discharge gradient. Include nearly balanced cases. Preserve a signed reference with upstream and downstream labels reversed.

Integrate changing water volume by exact finite-volume accounting. Start a conservative dissolved scalar on each side in separate tests. At the neutral join use one shared upwind flux and transfer the same mass with opposite signs. Compare a fixed spatial partition with the join represented twice but no storage at the join to an unsplit evaluation on exactly those cells. Check external storage against signed volume imported or exported. Repeat at doubled time resolution and include an intentionally missing return as a diagnostic positive control. Never infer total outflow from just one end.

## Evidence and decision

Require balance residual below 10⁻⁹ relative for water and tracer, no negative storage or dissolved mass, matching child and parent exchange on all tests and nonzero failure on a deliberately missing return. A geometric candidate must still pass the separate contact tests. This tests the proposed interface identities only. No field or production claim.

## Calendar and protection

Offline Sturgeon 2.1.3 research on the designated local model guest with a single CPU and 3 GiB memory, except the isolated public document retrieval. Earlier 2021 Bay geometry, 2022 aerial inspections, 2026 DWR map and model inputs are already approved for development. Reserve the 2005 measured discharge graph for a frozen equation test, if recoverable. No 2025, C97, USGS API calls, new operational or protected station series. Preserve all historical inputs, releases and configurations. No website, live map or production changes.

## Limits

Mixing, settling, residence time, interacting Bay pressure, and sediment-bound parcels require their own checks. The synthetic finite-volume equivalence test cannot certify an unmodified engine using new inputs.
