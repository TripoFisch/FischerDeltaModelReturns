# Does Sturgeon actually carry a parcel through both ends of the restored branch?

Can the unmodified Rust transport engine deliver mass under flood, ebb and reversal while preserving transit time and random spreading?

## Design

Use the current fdmr-compute NetworkTracer with its native FieldFile. Use only synthetic discharges and depths on the three retained passage geometries, tracing positive and negative velocity, a reversal, and zero flow. Hold each velocity constant or piecewise linear. Include a slack exposure near a proposed interior join and a large time step at the shortest arm. Keep the native parent-coordinate widths from the geometric study. Do not rewire or recompile production.

Compare the two-child split with a continuous tracked reach having two Bay-owned adapters outside and an explicit junction entry at each end. Use the same continuous reach with an ordinary terminal boundary as a direct reference on a no-exit profile. A second alternative has end cuts at opposite storage-free interface elements, each representing only the Bay side. Keep the Bay-only entry elements out of hydraulic inventories. Include the deliberately invalid two cuts on one original channel to test sensitivity to last-write selection.

Check no-spreading transit at 0.5 m/s against length divided by speed in both directions. Use a second time step and record actual exit location, phase and source identity, elapsed time, mass left, transferred and unaccounted. Test a reversal before the opposite end and exit through the same end. At slack release tracer a few meters before the neutral point with dispersion. Compare the fraction that crosses after one and several steps to an unsplit parent control. Test fixed seeds separately. Keep any random-spreading reflection at a synthetic junction visible.

## Evidence and decision

Require all initial mass to remain in water or be received exactly once at the correct interface within 10⁻⁹ relative, no spill or wrong-way transfer, and travel within one engine step plus the initial entry offset for both directions. Require slack penetration to agree with the uncut control within two percentage points and no new storage at the neutral point. Reversal may be delayed by no more than a step. Even successful tests would require a matched Bay-side transport, backtracking and UI study before release.

## Calendar and protection

Offline Sturgeon 2.1.3 research on the designated local model guest with a single CPU and 3 GiB memory, except the isolated public document retrieval. Earlier 2021 Bay geometry, 2022 aerial inspections, 2026 DWR map and model inputs are already approved for development. Reserve the 2005 measured discharge graph for a frozen equation test, if recoverable. No 2025, C97, USGS API calls, new operational or protected station series. Preserve all historical inputs, releases and configurations. No website, live map or production changes.

## Limits

This isolates transport on the network side. It cannot certify physical dispersion rates, a whole tide cycle, actual salinity or delivery through the Bay engine.
