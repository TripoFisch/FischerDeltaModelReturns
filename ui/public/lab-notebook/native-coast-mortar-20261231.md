# Can the Bay and coast carry one flow without slowing the fast channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/native-coast-mortar-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

We found a common offshore water transfer for two 14-day forecasts. It held the Golden Gate currents and protected fast flows and passed every spatial and time check. The exported meshes still have a separate storage error, so this remains a research result.

## Question

Can the Bay and the coast share one discharge across all 66 openings without smoothing the fast channel, and would that make each cell’s change in water level agree with the water passing through it?

## Method

Use all 336 hourly frames after publication in each of the 01:15 and 04:45 UTC issues of 31 December 2026. Verify the frozen identities, clock, common geometry and opposite face orientation. Split the fully supported portions of 43 and 45 hours from extensions. Both forecast windows overlap.

Integrate depth times normal velocity at every opening. Compare one-way transport, wave characteristics, shared pressure and constrained directional alternatives. Keep all 10,550 triangles inside the Golden Gate mask fixed and protect the normal transfer of the fastest quarter of interior faces within the deeper half of each mesh.

Reconstruct a common spatial transfer using local divergence-free vector corrections. Bound velocity, velocity gradients and jumps within cells and between timestamps. Split opposing transport at its actual zeroes and use the wet upstream salt and temperature trace.

Independently test whether the issued velocities already balance the stored volumes. Separate the fully represented shelf from the top 100 m of deeper water, test hard and mobile fast-path constraints and compute a necessary lower bound on motion. Check a matched 45-hour archive before and after publication.

## Measured

Net and local RMS differences in cubic metres per second, hourly and continuous-time water checks, direction changes, vector bounds, fast-channel disturbance and scalar donor support.

Absolute storage residuals on the exported cells, component-level capacity bounds and the sensitivity to bed-depth support on the archived coarsened field.

## Results

The midpoint net mismatch was only 1.32 and 1.28 m³/s. Integrating varying depth gave 147.07 and 164.90 m³/s. Bed slope and velocity variation explain almost all of it. Opposing transfers affected 27.4% and 26.3% of opening-hours. Individual opening RMS errors exceeded 6,300 m³/s even after the six section totals matched.

Freezing fast discharges solved the added water budget, but the first scalar test passed on just three frames per issue. Requiring the original outgoing stream during the pressure solve passed 326 and 316 hours. A wet donor trace passed 335 and 333. Matching whole-cell vectors, loosening flow direction alone, changing shape alone and global shear weighting all left failures.

Enforcing geometry during the pressure solve passed 671 of 672 hourly frames. The final exception cleared an independent, tighter speed calculation under the original limit. All 670 complete intervening intervals passed. The maximum additional water mismatch was below 1.5 × 10⁻⁸ m³/s. Linear interpolation of the correction alone would have missed about four million cubic metres per issue.

The candidate preserves the Gate interior and the integrated normal discharge of the selected fast faces at every hour. Only paths selected at both ends of an interval stay fixed throughout. At 158 and 112 opening-hours the pressure solution turned one previously active side where the two issued sides already disagreed. Velocities next to protected faces could still move by up to 0.236 and 0.206 m/s.

Absolute water-storage balance is a harder problem. Holding the fast paths fixed blocked 334 of 335 intervals in each issue. Near the Gate the largest blocked demand was about 18,300 m³/s in an extrapolated hour. Some path must change by at least 0.130 m/s at the worst time. Storing the mismatch alone would imply negative volumes in hundreds of isolated groups. Unconstrained motion caused new reversals or larger peak speeds.

The second publication’s archive supplied 44 source-supported intervals. The Gate-cut cells already had a depth-equivalent RMS water residual of 109.86 m/h on the coarsened input and 109.45 after publication. Matching depth to the velocity footprint lowered the first value to 106.13 but worsened the previously selected triangle. These are model water-budget diagnostics.

## Physics

A continuous common transfer can preserve the existing divergence on both meshes. Holding every persistent fast path while also balancing the measured geometry and issued storage is infeasible in 668 of 670 intervals.

## Prediction

N/A. There was no independent verification of a new forecast. The two parent fields give controlled numerical inputs only.

## Decision

Keep all operational fields unchanged. Retain the common-profile construction for research. Test resolved, depth-integrated normal transport before velocity averaging, especially at the Gate. Do not use the shared discharge result to claim that the original meshes already balance water.

## Limitations

Both issues share forecast times. There are no verifying observations in this experiment. The source comparison is on coarsened inputs. No conclusion about the original full-resolution solver or observed changes in water level follows.

The existing carrier’s water-budget residual remains. The coast is truncated to its upper 100 m at 932 nodes. Vertical exchanges, lateral storage and dry boundaries are incompletely represented. The continuous calculation covers 335 complete intervals per issue and gives no extra hour after the final sample.

A shared normal water profile permits a tangential jump. The numerical limits are nearly active and new directions are unverified. Encoding the vectors as ordinary nodal velocities could lose conservation. No new scalar forecast, browser product, released field or station score was generated.

## Reproduction

Use the linked study guide and verify.py for public aggregate checks. Seven constructed tests exercise the sign, scalar, geometry, graph and polynomial operators. The complete replay needs the five immutable input folders and the project’s numerical environment. The scripts reject inconsistent archive pairs and preserve both original fields.

## Record history

- 2026-12-31 · Registered the two-issue common-discharge comparison before scoring at 2026-12-31T09:29:24+00:00.
- 2026-12-31 · After the first two frames showed unsupported donor transfers, registered two constrained routing alternatives and a counterflow check at 2026-12-31T09:32:09+00:00.
- 2026-12-31 · Registered a two-sided local streamfunction lifting and stronger protected-cell check after the pilot showed arbitrarily large donor multipliers at 2026-12-31T09:35:13+00:00.
- 2026-12-31 · The initial two-frame water-only check did not establish unchanged velocity inside a protected triangle. Registered a full trace check before extending it to both issues at 2026-12-31T09:37:48+00:00.
- 2026-12-31 · After four certified contact failures and a pilot gradient violation, registered separate direction-aware and shear-aware physical alternatives at 2026-12-31T09:38:53+00:00.
- 2026-12-31 · Registered an exact geometric decomposition, six-section counterfactual and interval storage check at 2026-12-31T09:40:27+00:00.
- 2026-12-31 · After the large coastal storage diagnostic, verified the issued 100 m upper-water limit and registered a separation between the uncapped shelf and the truncated water column at 2026-12-31T09:43:00+00:00.
- 2026-12-31 · After the contact offset solved all water instances but failed the velocity screens, registered a joint pressure and transport cone projection at 2026-12-31T09:44:15+00:00.
- 2026-12-31 · After a conic pressure solve failed, registered diagnostic pressure alternatives with all prior direction failures retained at 2026-12-31T09:46:24+00:00.
- 2026-12-31 · After the pressure cone stopped at the 05 UTC extension hour on January 3, registered two independent zero-area profile changes at the failure at 2026-12-31T09:47:23+00:00.
- 2026-12-31 · The isolated frame exposes a conservative speed certificate that can fail although its actual maximum speed is below the limit. Registered an exact spatial velocity recheck at 2026-12-31T09:47:59+00:00.
- 2026-12-31 · After the exact spatial certificate covered all hourly frames, registered continuous, depth-aware transport on all 670 intervening intervals at 2026-12-31T09:49:24+00:00.
- 2026-12-31 · Registered an independent interval storage-closure trial over the two fully represented shelf domains and eligible exterior Bay at 2026-12-31T09:52:25+00:00.
- 2026-12-31 · The fixed-face volume test encountered disconnected pressure demands. Registered component-level lower bounds, an exact minimum-energy fast route and a fixed-footprint storage check at 2026-12-31T09:54:23+00:00.
- 2026-12-31 · The two storage failures identify the same Gate-exterior cell. Registered an independent remap and geometry comparison using the earlier authorized issue only at 2026-12-31T09:56:03+00:00.
- 2026-12-31 · Completed the two-issue checks and retained all failed alternatives at 2026-12-31T10:05:36+00:00. Independent reruns verified all 15 result files. Seven constructed numerical checks passed. No production changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/native-coast-mortar-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/native-coast-mortar-20261231.json)
