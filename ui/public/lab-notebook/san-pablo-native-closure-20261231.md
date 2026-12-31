# Can a San Pablo channel correction stay inside the selected cells without creating water or salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-closure-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Two ways to redistribute water stayed balanced over 336 hours. Returning those currents to ordinary velocity nodes lost the balance every hour. Only the closed local transport field advanced to a separate shear test.

## Question

Can the local channel and shoal velocity contrast be expressed on Sturgeon cells while preserving the external transport, water volume and salt of every closed component?

## Method

Freeze the 01:15 UTC Bay–Delta package from 31 December 2026 and the private 03:00 UTC Saint-Venant calculation saved at 03:25:22, using only its recorded forcing and survey. Retain hashes and actual calculation time. Reconstruct the seven local section speeds from the stored forcing. Verify agreement with recorded section controls before using them.

Use only exact shared hourly times and fully wet mesh triangles in the surveyed San Pablo corridor. Exclude every face across the selected boundary and every dry edge. Keep all prescribed opening fluxes unchanged. Distinguish the deeper channel from shoals at the prior four-metre divider used in the seven-section test.

Compare direct insertion of the channel anomaly, a pressure projection that closes each control volume, and a second construction using a vertex streamfunction with no boundary transport. Each trial uses the same unaltered external control. Test third-layer or whole-column transports only where fields support them. Do not infer an observed velocity profile from salinity layers.

Inspect water conservation, dry and wet mask stability, and a conservative salinity update with equal and opposite volume fluxes. Apply a donor-cell CFL bound and require no new extrema. Check cell closure again after rounding the fields through the existing nodal encoding. Treat exact face transport and browser-sampled velocity as separate products.

Use only observations on matching forecast dates and axes at the available sensor depths. A future sample can count as prospective only after the actual trial receipt. Exclude the historical 2024 meters from this 2026 test. Do not inspect protected holdouts.

Use the measured seven cross-section widths for the corridor, with half of each local connected width on either side of the surveyed axis. Keep the connected wet component intersecting that axis. For each UTC hour take the solved deep and side speeds at the middle of each local reach. Preserve the control's cross-channel speed. Score the perturbation's ability to move the along-channel component toward the indicated speed as a diagnostic only. The hydraulic values themselves are not observations.

Use volume-integrated fluxes normal to each internal face. For the projection, weight pressure conductance by wet face area divided by the distance between the centroids. For the streamfunction, minimize volume-weighted velocity error in the selected patch. Use the original depth-mean field for the carrier. Repeat the salinity balance over a one-hour incremental transport test per frame, with donor-cell steps at no more than 80 percent of the available volume. This is a sequence of isolation tests, not a cumulative salinity forecast.

## Measured

Reject a physical intervention if the maximum residual per cell exceeds one part per hundred million of the largest flux or the relative salt change from internal redistribution exceeds one part per billion. Reject silent zeroing, mask changes, unsupported depths or replacement outside the patch. Never promote a field on a numerical check alone.

## Results

The private 14-day trial was saved at 03:35:29 UTC on 31 December. Its first target was 04:00 UTC. The primary solver controls matched the stored speeds exactly. Every one of the 336 hours was in the future. Of the 1,457 selected triangles, 643 had more than four metres of still depth and 814 were shallower. The patch has 2,087 internal and 197 boundary faces.

Direct insertion failed all 336 hours, creating up to 4,914 m³/s of local imbalance. The pressure projection reduced the largest residual to 1.40 × 10⁻⁹ m³/s or less. The streamfunction gave at most 9.10 × 10⁻¹³ m³/s even after the exact transport format was read back at 1,341 hourly and intervening times.

Each one-hour redistribution preserved the volume-weighted salt tracer within 4.1 × 10⁻¹⁶ relative change. The largest salinity range excursion was about 10⁻¹² PSU. The most demanding hour used 112 substeps. These tests reset the carrier at each hour.

Reconstructing conventional nodal velocity fields failed all 336 hours for each conservative method, even before quantization. After encoding, the worst imbalances reached 1,099 m³/s under pressure projection and 1,144 m³/s with the streamfunction. The mismatch comes from averaging a different field on each side of a face.

Against the seven-section target, the mean hourly velocity mismatch in deep cells fell from 0.157 to 0.116 m/s, and over shoals from 0.196 to 0.141 m/s, for the streamfunction. These figures measure agreement between calculations only. The calculation occasionally changed a cell's depth-mean velocity by more than 1 m/s. The next check tests excessive jumps.

## Physics

A closed patch cannot create discharge. A faster channel must give up the same volume through adjacent cells or exchange with storage. Check exact face fluxes separately from the velocities sampled at nodes for the browser.

## Prediction

An engineering test can establish closure. A claim of better forecast accuracy also requires matching observations on the correct dates, depths and velocity axes.

## Decision

Reject direct velocity insertion and the nodal export. Keep the pressure projection as a numerical comparison. Test the streamfunction in private only. No forecast was replaced.

## Limitations

The source required exclusion of 112 nodes for incomplete fields or insufficient water across the full grid. Only the fixed wet patch was used. A closed perturbation leaves external inflow and outflow fixed. This is an isolated incremental experiment.

Salt is represented by salinity times water volume. It is a tracer budget, without density conversion to a measured salt mass. The sequence tests individual frozen hours and cannot establish 14-day salinity skill.

## Reproduction

With the installed Sturgeon Python and Rust packages, NumPy and SciPy, run trial.py CYCLE VALIDATION_ROOT HYDRAULIC_FORECAST NEW_PRIVATE_FOLDER. Use the Sturgeon version from the 01:15 UTC issue on 31 December and the sealed 03 UTC section trial with its receipt. Retain the locked files for the subsequent diagnostics.

The linked receipt includes checksums of the exact source, output files, and the parent forecast. A rerun must have its own later receipt. Only the original run can count as the recorded launch.

## Record history

- 2026-12-31 · Registered the three approaches and conservation gates before running the patch tests.
- 2026-12-31 · Before calculation, inspection of the source branch setup identified the seven-section split as 1.6 m and the earlier alternative as 4 m. Use 1.6 m to assign the two hydraulic branches and 4 m only to report separate deep and shallow groups. Keep the stricter no-edit rule at external nodes.
- 2026-12-31 · Before the solver comparison, an eligibility pass found two dry nodes at one instant on the original grid. The compatible transport reader requires at least 0.10 m of water at every node, across every frame. Keep that rule. Test a private submesh with fixed support over the pre-issued forecast, with zero streamfunction on its boundary. No clipping or substitution is permitted.
- 2026-12-31 · Rejected the direct and nodal methods. Preserved the exact transport trial for a separate velocity safety check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-closure-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/san-pablo-native-closure-20261231.json)
