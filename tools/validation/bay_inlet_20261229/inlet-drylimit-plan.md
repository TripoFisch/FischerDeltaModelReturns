# Can a shallow crossing stay dry at the lower table boundary?

The first overspill harness rejected an out-of-table dry state before any tide run. Does the same mechanism pass the original checks when dry extrapolation is set to its analytic value?

## Design

Keep the original failed synthetic test, code, input identities, thresholds and all proposed station and speed criteria. The first experiment extrapolated its lowest nonzero slope below the survey table. Independently reproduce the failure on both meshes and record frequencies and magnitudes. Require every affected test contact to be at the −3 m lower boundary. Add an explicit zero-valued branch only when the evaluated head is below −3 m, where all contacts are dry. Keep the entire in-range law and every other support choice unchanged.

Retain the original permanent pressure and storage grid at 100 m and 200 m. Use only the registered two historical development intervals, 300 s steps, 3 m cutoff and the unchanged geometry opening. Use no tuned parameters and no velocity targets. Preserve the original pressure, volume and momentum equations on every deep face. Do not overlap those faces with the added paths.

At every adjacent pair of 20 m pixels belonging to different owners, trace the lowest available saddle back to each owner’s permanent core within that owner. Use four-neighbour connectivity and minimize the highest bed elevation encountered on a path. Count isolated parcels and omit their cross-owner contacts. Record those paths as unavailable. Retain all original water volumes. Take the higher saddle on the two sides and round it upward to the next storage-table level at 0.1 m spacing. This intentionally delays uncertain wetting by up to 0.1 m.

For each supported contact of width w and threshold b use the difference of potentials F(η) = w √g [max(0,η−b)]³ᐟ² / 3. The local derivative w √(g h) / 2 splits a shallow-water pressure disturbance equally across identical still pools. Use linear interpolation of F on the registered 61 storage levels. This trial treats the entire path as one overfall and makes no claim to resolve the actual pressure distribution along it.

Integrate cross-flow at the new step with equal and opposite budget entries in the two cells. Use an implicit sparse pressure correction, stage derivative near mean water as a preconditioner if needed, and bounded acceleration of the same nonlinear residual. Track minimum power, aggregate crossing rate and the distinction between residuals with and without this new physical transfer. Preserve the earlier confluence mass checks and prior controls.

## Evidence and decision

Test closed, level, reverse and partially inundated contacts before scoring. Require transfer below 10⁻¹⁰ m³/s when both cells are dry relative to the same contact or heads are equal. Check summed flux below 10⁻⁶ m³/s, no adverse transfer to −1 W, no permanent contact duplication, no increase of water on the high side, and no net budget defect above the previous 1 m³ per-step sum bound. Require the highest local head to stay inside the measured table bounds during the complete nonlinear replay.

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

Keep any aborted calculations in the evidence. Treat the mobile-face criterion separately from the new cross-flow. A passing screen warrants further independent measurements, since velocity on the shallow path is unresolved. No issued forecast comparison.

## Calendar and protection

Use the 2019 Rijkswaterstaat bed, water-level source files and numerical methods already archived by the Dutch and Zeeland studies alongside Sturgeon 2.1.3. Use only their familiar continuous ordinary and Storm Pia development records. Their original interval with incomplete spin-up remains excluded. Never load the recent independent transfer records in tuning. Request no new observations. No 2025, C97 or other protected campaign. Keep original plans and outputs intact. No changes to production, deployment or public scoring. Run all numerical comparisons on the designated research guest.

## Limits

The crossing law is derived from local wave impedance. It omits the horizontal travel time, inertia and drag along paths that may be kilometres long. The pressure driving a large shallow cell is still its owner’s single water level. Historical stages alone cannot validate speed.
