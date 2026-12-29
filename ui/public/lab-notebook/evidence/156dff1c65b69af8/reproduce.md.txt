# Reproduction and safeguards

## Compact public audit

Run `python quickcheck.py` here with Python 3.11 or later. The standard-library script checks the registered file hashes, both velocity baselines, matched times and coverage, failures, numerical safeguards and timing decisions. It tolerates CRLF checkout for public text identities. The full numerical scripts use exact LF file bytes. The [input ledger](sources.json) ties the earlier survey and pressure calculations to specific source and reported results. Read [the output log](checks.txt) for versions.

## Clocks and current conventions

At each of the 31 model contacts positive flow enters the Bay mesh. Rows 97 through 593 span 124 hours in 900-second steps. Only the intervening rows contribute to the reconstruction errors. Direction tests use absolute target magnitude above 10⁻⁶ m³/s. A sign change counts when two adjacent samples have strictly opposite signs. Match same-direction reversals once, greedily by nearest time within three hours. Integrate linear segments of the reconstructed quarter-hour error, splitting intervals where the error crosses zero. These are errors relative to original model inputs. The flow was never a meter record.

Denote absolute target discharge by Q in m³/s. The earlier strict numerical budget is 0.0001 + 0.00001 Q and the release budget is 0.01 + 0.000002 Q. Retain each separately. The stored pressure results use single-precision velocities. The wide check evaluates their edge-mean inward velocities, edge widths and mean depths in double precision. The public [hourly cases](hourly.json) record every known or regenerated endpoint transport.

For the known-tide treatment, compute uₐ and h at every time from the same prescribed M2, K1 and atmospheric pressure modes used in the pressure reference. At retained times compute pressure-only transport from (u − uₐ) h. Interpolate this transport, add the missing quarter-hour flow relative to the interpolated pressure-only discharge, divide by the current h and finally add uₐ. On the other path interpolate h and uh separately, then add the missing discharge and divide by interpolated h. Each interior comparison uses mean velocity at a triangle centroid. The scalar statistics use vector differences in m/s, with and without area weighting. Velocity checks require lower RMS in both cases, plus limits on the 99th percentile and maximum against the better of the two linear references for each region. All calculations use the same hidden times. Cumulative counts across different spacings or meshes would double-count the same inputs.

## Surface transport

The fixed triangle subset requires a known lower bound of 0.10 m on every vertex after subtracting all three constituent amplitudes, and an open-water connection. Hold the deposit into each opening in proportion to width times still depth. Solve the weighted graph Laplacian for equal and opposite exchange at every shared edge. The sea is the grounded outlet. Check the residual at each contact and the signed sum over every cell. The opening-only control omits the interior exchange and retains its expansion term. Only the two balanced graph treatments justify a constant transport within each triangle.

The cubic streamfunction uses endpoint differences on each triangle edge. Its shared vector trace is quadratic. For endpoint normal transports a and b and required mean u, choose the midpoint normal transport (6u − a − b)/4. Simpson integration then gives exactly u. The affine variant maps the vector transport by the adjugate of the local Jacobian before forming the split cubic. It maps back by the Jacobian divided by its signed determinant. Evaluate shared edges and spokes at five locations, recompute edge integrals, and check divergence by centred differences in physical coordinates. The table of bounds multiplies the worst basis discrepancy by the largest L1 norm of the forcing residual at a hidden sample. Double the trace error bound before comparing two neighbouring fields. Tangential jumps, bank leakage, slope and speed are different checks.

## Global energy and flow constraints

Use the earlier geometry-weighted transport basis at each of the 31 openings. In each triangle allow changes in the three vertex streamfunction values, six components of vertex transport and three edge-midpoint tangential transports. Assemble shared unknowns across triangles, with the scalar increment zero at the exterior and both transport components zero where a solid bank meets a node. The rotated gradient of the scalar increment’s linear interpolant changes the edge means. Reconstruct each local split cubic with this update and the shared controls.

For transport q, the minimum-energy objective integrates |q|²/h over each triangle, with h equal to its still depth. Compare exponents 2 and 5/3 in the denominator. Use an affine Duffy map from the unit square to each subtriangle, followed by three-point Gauss–Legendre integration in each axis. The quartic square of the transport times the map’s Jacobian has degree at most five in either coordinate. The common matrix has 27,486 free controls. Scale by the inverse square root of its diagonal and solve all 31 right sides. Ratios in [the result](variational.json) compare each optimized quadratic with its value when all free controls are zero, a feasible field with the same boundary integrals.

For [the alternative costs](subframes-viscosity-plan.md), one target is the piecewise-linear interpolation of the still-water pressure response multiplied at nodes by still-water depth. Replace q by its difference from that target in the squared norm. For the separate gradient penalty add the integrated squared physical gradient of q multiplied by the squared triangle inradius and divided by h. The plan calls the length a hydraulic radius. The implemented geometric length 2 × area / perimeter is the triangle inradius. This is a penalty on a transport gradient at the local grid scale. There is no fitted turbulence coefficient. A third alternative combines both choices.

## Retaining every time

[Shallow-step acceleration](subframes-shoals-plan.md) uses the wet finite-element operator, all current wet fractions, the true active graph and a relative residual gate. The ordinary restricted inverse extends the active residual by zero, applies the fully wet still-water inverse and takes the supported result. If B denotes the inverse on the flagged local patch, M the restricted inverse and A the pressure operator, the two variants use B + M and B + (I − BA)M(I − AB). In both cases a rejected attempt returns to direct pressure. [The order experiment](subframes-ordering-plan.md) changes only the direct sparse factorization on these shallow frames. Every method has an unsupported completely dry control.

Times cover `match_crossings` on already prepared model fields. The shallow methods were run three times in cyclically shifted order, then selected by median time among those passing. The combined sample repeats the direct, earlier wet-only and selected shallow methods three times. Controls and selected methods have separate dictionaries of timings. Timing decisions in the public summary are tied to those runs. Different machine load can change selection in a later execution. Single paired transfers, where present, support only an exploratory numerical comparison.

## Peak decomposition

The [attribution code](attribution.py) uses the same input contact rates and wet support as the full pressure solver. At each of three times j in a selected interval, let rⱼ be the 31 target discharges minus the ambient section flows. Let Mⱼ give the pressure-only velocity at the specified triangle centre for unit discharges, multiplied by its instantaneous mean depth. Rebuild these columns from one positive pulse per contact and repeat contacts 0, 14 and 30 with a negative pulse. Let B be the corresponding continuous correction basis, W the linear interpolation operator between endpoints and t the time of the reported peak. Then the discrepancy at the selected site, multiplied by its current depth, is the sum of

    W(M r) − Mₜ W(r)
    (B − Mₜ) (rₜ − W(r)).

The separate terms describe the changing transport response to the retained forcing and the difference between transport bases applied to the missing input. Keep both signs in each coordinate. Compute distances to the nearest represented edge segment for each contact, clipped at the two endpoints. The coordinates are averages of the three source mesh latitude and longitude values, verified against the original mesh identity. The direct reference includes single-precision fields. Allow the small recorded reconstruction differences instead of forcing a perfect decomposition through rounding.

## Time interpolation and transfer

Compute a matrix of interpolation weights by applying the chosen linear operator to an identity matrix. The four operators are linear interpolation, cubic spline with zero second derivative at the two outer ends, the four-point local Lagrange polynomial, and the local constrained M2 and K1 fit in [the alias test](clock_error.py). Both sides of a gap are required. In contrast to the first coarse-clock test, all four quarter-hour methods retain the exact contact rates and the prescribed analytical ambient fields. Apply the same weights to all pressure transports and corresponding contact rates. Keep the residual due to the stored velocity precision in the section check. All four methods may be compared with the pressure-only controls under the raw_ names.

At nodes touching one shore segment, a column of the [free-slip basis](slip.py) is the unit tangent. All other fixed shore vertices retain zero transport. Project the matrix and right-hand sides onto this space and recheck the normal component independently. A reported sign count for the added current requires an absolute target over 10⁻⁶ m²/s and a local absolute value over 10⁻⁸ m²/s. These are point transports, distinct from the section totals. The bank and continuity proofs apply to the added correction. There is no test of every point in the entire background current.

The [finer shoreline calculation](shoretransfer.py) keeps every sixteenth quarter-hour index and checks the three omitted hourly indices per interval, 93 in all. Its internal time axis uses the same row labels as the original. The data array has placeholders for absent reference positions. Only retained and scored hourly positions are read. The output field named `both` means the intersection over clocks evaluated by that script. It covers two clocks in [the original transfer](slip.json) and one in [the finer shoreline transfer](shoretransfer.json). The additional shoreline does not provide a fresh time window.

## Full replay

Start from the environment and private inputs in [the earlier clock guide](../bay_crossclock_20261229/reproduce.md). Keep PASSAGE, PASSWORK, IMPEDANCE, IMPWORK, all earlier source paths and archives. Set CROSS to the earlier source directory and CWORK to its private crossclock workspace. Retain BAYMESH and FV from [the 2021 NOAA mesh test](../bay_fvcom_20261229/README.md). FV supplies the hash-checked active.npz. RESEARCH/input/extract.zip is the earlier 2026 historical input. The peak reconstruction reads only the element metadata from that archive. Use one CPU, one numerical-library thread, 3 GiB and no external data service. No Python module in this study should be imported from a running deployment. The changes to lookup functions occur in the experiment process only.

Use one fresh copy of this directory called bay_subframes_20261229 for each numerical command. Include the registered plans, scripts, all SHA-256 files and all delivered public reports except the one named on that line. Set ST to a new private directory called subframes containing an empty lab subfolder. Add the fresh source copy, CROSS, IMPEDANCE, PASSAGE and the prior dependency paths to PYTHONPATH in that order. Run from the selected copy. The writers refuse to overwrite an existing output. Keep supplied parent reports in each independent copy because some parent hashes include timings. Regenerated wall times will vary and must not replace the hash-checked inputs to a later test.

| Run | Output to omit in this fresh copy |
|---|---|
| `python clock_error.py` | alias.json |
| `python hourly.py` | hourly.json |
| `python budgets.py` | budgets.json |
| `python withheld.py` | withheld.json |
| `python stream_trial.py` | stream.json |
| `python stabilize.py` | resistance.json |
| `python shoals.py` | shoals.json |
| `python energy.py` | variational.json |
| `python ordering.py` | ordering.json |
| `python shear.py` | viscosity.json |
| `python attribution.py` | attribution.json |
| `python pressure_clock.py` | pressuretime.json |
| `python slip.py` | slip.json |
| `python shoretransfer.py` | shoretransfer.json |

A formatting attempt for the final transfer could not write in place under the guest’s read-only ownership rules. The source was formatted in private scratch, copied back and checked before freezing and running the numerical test. No revised score was selected.

The private file subframes-research-archive.tar.gz has SHA-256 `1f23969f1a1bb5f54a5157759c8a67be9bed65ab9df5f9da27992f89632def09`. Its [member list](bundle.json) covers all 48 compressed arrays, including interpolation weights, original-input comparisons, pressure response traces and paired precision controls. Repeated desktop checkouts may change line endings in a source file. Restore LF endings for a full replay. The compact public check needs no private archive or numerical dependencies.
