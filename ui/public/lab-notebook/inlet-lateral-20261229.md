# Can surveyed shared banks distribute the pressure load across real shallow paths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-lateral-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Instant pressure sharing removed most of the artificial load from the deep cell, but ordinary water levels became less accurate.

## Question

A one-owner assignment compresses the drainage of several square kilometres into one model face. Can simultaneous pressure sharing along mapped water interfaces remove this sensitivity without moving a single parcel?

## Method

Use the same 100 m and 200 m mobile grid, Rijkswaterstaat data, 3 m cutoff, registered physical opening and pressure iteration as the verified velocity control. Keep the exact stage-dependent volume of every 20 m parcel at uniform equilibrium and identical initialization at each launch. No new field observations. Use the measured deep-core volume plus a separate shallow storage curve for each existing owner. Keep volume change in the same implicit continuity equation as every gate and intercell flux.

Verify constant uniform levels at −2, 0 and +2 m and global equality to the original storage at every tabulated elevation. The area and volume partition must have nonnegative stage derivatives and no lost nominal water. Check a nonuniform synthetic pressure field for weighted storage equality, positive finite mobile water and bounded internal storage. Score the two development periods under the identical registered station and current checks, at 300 s on both 100 m and 200 m. Do not reinterpret a numerical, negative storage or tide failure as a successful correction.

Construct an equilibrium pressure map on all assigned passive areas. For every pair of owners, integrate width times √(g times depth) over their shared, submerged 20 m edges at NAP, excluding any edge already represented by two active pixels. Require connected NAP water on both sides. Use its symmetric graph Laplacian L. Couple each owner to its mobile stage with diagonal mobility C, the incident permanent face capacities from the independent lag test. Solve P z = (diag(C) + L)⁻¹ diag(C) z for the passive stage. Supply the corresponding passive volume to mobile cells through the transpose Pᵀ. Pressure and storage work must be dual under arbitrary increments. Never create a new pressure adjacency through disconnected or dry land. No monitoring-site selector or fitting term.

## Measured

On the two surveyed meshes test the adjoint dot product to relative 10⁻¹⁰, bounded passive stages, exact uniform response and total assigned volume to 1 m³. Report the apparent load on the old extreme cell at NAP before and after redistribution, including source and destination weights. Continue to distinguish the calculated mobile velocities from any implied shelf current.

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

## Results

At the 100 m hot spot the passive area loading fell from 7.137 to 0.192 km². The pressure and volume operators passed their transpose test with relative discrepancy 1.5 × 10⁻¹⁶. All original equilibrium volumes were retained.

The 100 m maximum fell to 2.54 m/s for the ordinary period and 4.94 m/s in Pia. Ordinary mean RMS increased by 1.41 cm, outside the 1 cm limit. The storm maxima differed by 25.8% between grids.

## Physics

Distribution via the approximate wet network altered the load immediately at any tide, including when some mapped paths might actually have been dry.

## Prediction

The stage penalty and large inter-grid disagreement rule out this approach.

## Decision

Reject instantaneous pressure sharing. Test crossings with water-level thresholds instead.

## Limitations

This is an equilibrium reduced pressure operator. Paths use mean-water support. A pathway can be absent at lower tidal stages. Shared pressure introduces a spatial communication shortcut and does not determine a true shelf current. A successful diagnostic would warrant an independent finite-time, wetting and drying test.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject instantaneous pressure sharing. Test crossings with water-level thresholds instead.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-lateral-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-lateral-20261229.json)
