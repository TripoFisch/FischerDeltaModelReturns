# Does Sturgeon actually carry a parcel through both ends of the restored branch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-advection-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

An internal junction blocked almost half of the expected random crossing at slack. Keeping a continuous reach avoided that barrier.

## Question

Can the unmodified Rust transport engine deliver mass under flood, ebb and reversal while preserving transit time and random spreading?

## Method

Use the current fdmr-compute NetworkTracer with its native FieldFile. Use only synthetic discharges and depths on the three retained passage geometries, tracing positive and negative velocity, a reversal, and zero flow. Hold each velocity constant or piecewise linear. Include a slack exposure near a proposed interior join and a large time step at the shortest arm. Keep the native parent-coordinate widths from the geometric study. Do not rewire or recompile production.

Compare the two-child split with a continuous tracked reach having two Bay-owned adapters outside and an explicit junction entry at each end. Use the same continuous reach with an ordinary terminal boundary as a direct reference on a no-exit profile. A second alternative has end cuts at opposite storage-free interface elements, each representing only the Bay side. Keep the Bay-only entry elements out of hydraulic inventories. Include the deliberately invalid two cuts on one original channel to test sensitivity to last-write selection.

Check no-spreading transit at 0.5 m/s against length divided by speed in both directions. Use a second time step and record actual exit location, phase and source identity, elapsed time, mass left, transferred and unaccounted. Test a reversal before the opposite end and exit through the same end. At slack release tracer a few meters before the neutral point with dispersion. Compare the fraction that crosses after one and several steps to an unsplit parent control. Test fixed seeds separately. Keep any random-spreading reflection at a synthetic junction visible.

## Measured

Require all initial mass to remain in water or be received exactly once at the correct interface within 10⁻⁹ relative, no spill or wrong-way transfer, and travel within one engine step plus the initial entry offset for both directions. Require slack penetration to agree with the uncut control within two percentage points and no new storage at the neutral point. Reversal may be delayed by no more than a step. Even successful tests would require a matched Bay-side transport, backtracking and UI study before release.

## Results

The unmodified Rust engine passed all 72 deterministic trips for each of the split, junction-ended and separate-end-cut representations. Writing two cuts on a single element failed 36 of 72.

After ten minutes at slack, 47.4% on average had crossed a point 3 m from release in the unsplit control. The child-junction representation passed none. Both alternatives with external adapters matched the parent in every tested seed and placement.

There were 4,096 parcels per dispersion case. All dissolved mass was accounted for.

## Physics

The engine intentionally reflects diffusion at junctions. A fictitious interior junction changes transport even if steady advection and mass accounting pass.

## Prediction

This is a synthetic engine test, not a Bay forecast. No empirical dispersion rates were estimated.

## Decision

Reject the artificial interior junction. Advance only a continuous physical branch with two independently checked interface contacts for future testing.

## Limitations

This isolates transport on the network side. It cannot certify physical dispersion rates, a whole tide cycle, actual salinity or delivery through the Bay engine.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the artificial interior junction. Advance only a continuous physical branch with two independently checked interface contacts for future testing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-advection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-advection-20261229.json)
