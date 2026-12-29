# Can shallow water cross the mapped flats as the tide rises?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-overspill-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The first shallow-flow test caught a nonzero discharge in a completely dry synthetic case. No observed tide was scored with the defective rule.

## Question

Instead of assigning passive storage a new pressure or exchange time, will letting water cross its surveyed perimeter reduce artificial jets without weakening the tide?

## Method

Retain the original permanent pressure and storage grid at 100 m and 200 m. Use only the registered two historical development intervals, 300 s steps, 3 m cutoff and the unchanged geometry opening. Use no tuned parameters and no velocity targets. Preserve the original pressure, volume and momentum equations on every deep face. Do not overlap those faces with the added paths.

At every adjacent pair of 20 m pixels belonging to different owners, trace the lowest available saddle back to each owner’s permanent core within that owner. Use four-neighbour connectivity and minimize the highest bed elevation encountered on a path. Count isolated parcels and omit their cross-owner contacts. Record those paths as unavailable. Retain all original water volumes. Take the higher saddle on the two sides and round it upward to the next storage-table level at 0.1 m spacing. This intentionally delays uncertain wetting by up to 0.1 m.

For each supported contact of width w and threshold b use the difference of potentials F(η) = w √g [max(0,η−b)]³ᐟ² / 3. The local derivative w √(g h) / 2 splits a shallow-water pressure disturbance equally across identical still pools. Use linear interpolation of F on the registered 61 storage levels. This trial treats the entire path as one overfall and makes no claim to resolve the actual pressure distribution along it.

Integrate cross-flow at the new step with equal and opposite budget entries in the two cells. Use an implicit sparse pressure correction, stage derivative near mean water as a preconditioner if needed, and bounded acceleration of the same nonlinear residual. Track minimum power, aggregate crossing rate and the distinction between residuals with and without this new physical transfer. Preserve the earlier confluence mass checks and prior controls.

## Measured

Test closed, level, reverse and partially inundated contacts before scoring. Require transfer below 10⁻¹⁰ m³/s when both cells are dry relative to the same contact or heads are equal. Check summed flux below 10⁻⁶ m³/s, no adverse transfer to −1 W, no permanent contact duplication, no increase of water on the high side, and no net budget defect above the previous 1 m³ per-step sum bound. Require the highest local head to stay inside the measured table bounds during the complete nonlinear replay.

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

Keep any aborted calculations in the evidence. Treat the mobile-face criterion separately from the new cross-flow. A passing screen warrants further independent measurements, since velocity on the shallow path is unresolved. No issued forecast comparison.

## Results

A test point 0.1 mm below the lower table bound produced a spurious response as large as 0.001981 m³/s. There were 150 failures on the 100 m grid and 68 on the 200 m grid.

Every failing contact was at the earliest represented stage of −3 m NAP. The original function extrapolated its first positive slope below the lowest stage.

## Physics

A fully dry pair must have zero transfer even just below the lower table boundary.

## Prediction

No tide result can be attributed to this original formulation.

## Decision

Stop at the synthetic check and preserve the failure. Test an explicit zero dry branch in a distinct registered experiment.

## Limitations

The crossing law is derived from local wave impedance. It omits the horizontal travel time, inertia and drag along paths that may be kilometres long. The pressure driving a large shallow cell is still its owner’s single water level. Historical stages alone cannot validate speed.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Stop at the synthetic check and preserve the failure. Test an explicit zero dry branch in a distinct registered experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-overspill-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-overspill-20261229.json)
