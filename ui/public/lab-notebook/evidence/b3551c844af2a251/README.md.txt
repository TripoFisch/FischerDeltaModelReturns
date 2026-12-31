# Preserve the channel before averaging the currents

**The Golden Gate loses more flow when current is averaged across the channel than when it is averaged through depth.** In the complete five-cell comparison, accounting for the original grid and where its water moves reduced a local volume discrepancy from 133.60 to 1.58 metres of equivalent water depth per hour. This is an internal conservation test. No tide gauge recorded a 134-metre error, and there is no measured forecast score from this experiment.

**Decision.** Continue testing the bounded, depth-resolved transfer. Keep the published model unchanged. A separate check found an unresolved direction conflict near the Delta, and the source's actual small-step boundary fluxes are unavailable.

## What was measured?

The [previous experiment](../native_coast_mortar_20261231/README.md) found that making Bay and coast agree on offshore flow still left substantial imbalance near the Golden Gate. We went back to [NOAA's original 03 UTC SFBOFS forecast](https://noaa-nos-ofs-pds.s3.amazonaws.com/sfbofs/netcdf/2026/12/31/sfbofs.t03z.20261231.fields.f004.nc) for 31 December 2026. The frozen 04:45 UTC issue was available at 06:37:35 UTC. The 14 hourly frames from 07:00 through 20:00 UTC give 13 complete intervals. These are corresponding numerical fields within one issue. They do not constitute a new prospective or independent observation test.

The [source receipt](receipt_grid.json) lists 27 objects or ranges totaling 307,729,467 bytes. The first full file and the remaining byte ranges supply all 14 current and water-level frames, wet flags and four complete profiles of salt and temperature. All recovered coarse fields matched their archived arrays exactly. The full first frame was also checked directly against its NetCDF variables. All sampled nodes and elements reported wet.

The source has 54,120 vertices, 102,264 triangles and 20 equally thick fractions of the local water column. The retained grid has 8,170 vertices and 12,656 triangles. The Gate cut comprises three openings. Positive discharge points out to sea.

| Opening | Width in metres | Mean bed depth in metres | Fine segments |
| --- | ---: | ---: | ---: |
| Southern shoulder, 4374 | 616 | 18.18 | 7 |
| Deep middle, 11684 | 890 | 88.24 | 9 |
| Northern shoulder, 5178 | 615 | 32.85 | 6 |

## Where was flow lost?

A cell's imbalance is outward flow plus the rate at which it fills. Divide by wet surface area to turn this into an equivalent water-level rate. We report its root mean square, weighting by area across all cells and intervals in the group. The Gate subset overlaps the interior and exterior groups. Small cells can have very high rates when large opposing transfers nearly cancel. Each shared edge uses one signed transfer.

All methods below use the same 11,740 completely covered cells, including five beside the Gate, 2,044 outside and 9,696 inside. Intersected source triangles supply water-level storage. At 0, 30 and 60 minutes we use the two issued states and their midpoint, then Simpson weights of 1, 4 and 1 divided by 6. This integrates a product of linear interpolants exactly. It is an approximation for a nonlinear limiter. The first four comparisons retain the original planar axes. The last three rotate east and north to the verified local map axes.

| Carrier | Gate RMS m/h | Exterior RMS m/h | Interior RMS m/h | Deep opening RMS difference from its direct trace, m³/s |
| --- | ---: | ---: | ---: | ---: |
| Existing velocity remap | 133.60 | 5.592 | 5.989 | 19,425 |
| Multiply depth and current before the same averaging | 127.43 | 5.395 | 5.957 | 17,580 |
| Integrate the original element currents on each crossed segment | 17.59 | 1.393 | 1.879 | 0 |
| Continuous transport at fine vertices | 8.44 | 0.477 | 0.901 | 3,364 |
| Projected direct trace | 18.45 | 1.363 | 1.885 | 0 |
| Projected fine vertices | 8.14 | 0.440 | 0.891 | 3,376 |
| Projected bounded median transfer | **1.58** | **0.086** | **0.427** | **1,246** |

The direct trace is a numerical reference, using the matching axes in each row. We average the two traces on an exactly shared fine edge. The actual flow there can be ambiguous. The continuous fine-vertex alternative was evaluated alongside the primary methods and should be treated as exploratory. Substituting original coarse storage changed the initial scores by less than 0.001 m/h. The first-moment shortcut worsened the previously selected exterior cell 9820 from 119.19 to 131.88 m/h. See [full comparison](resolved.json).

With the original axes, the middle opening's peak outflow dropped from 79,587 to 54,091 m³/s in the existing export. Restoring it exactly by a circulation preserved all local divergences, but raised the southern shoulder's discrepancy from 657 to 2,803 m³/s and changed one surrounding speed by 0.50 m/s. Merely replacing all three transfers increased the five-cell residual from 8.44 to 45.83 m/h. See [pressure and bearing controls](transit.json).

With the projected axes the bounded method gives 77,930 versus 79,868 m³/s at peak outflow and −75,039 versus −76,478 m³/s on the flood. It preserves both hourly changes of direction. We verified NAD83 California zone 2 by projecting every source node to within 0.10 m of its stored coordinates. Independent planar vertex areas differed from the file's control areas by up to 0.271%. The source does not contain every internal flux needed to reproduce its own time integration.

## How the transfer works

FVCOM uses vertex-centred control volumes, as described by [Chen and colleagues](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2006JC003485). Each triangle contributes one quadrilateral to each corner. We estimate transport on the median segments from the original element velocity and linearly varying wet depth. Each interior half of an original triangle edge receives one common flux. Around an interior vertex, select the circulation closest to both element traces. Split each quadrilateral along the vertex-to-centroid diagonal. The three outward fluxes on each subtriangle define its lowest-order Raviart–Thomas vector field. The normal component is continuous across each shared segment. Integrate it at the exact intersections of the new edges with these subtriangles.

The initial method spread a control volume's divergence uniformly. [Independent checks](check_dual.json) cover 613,584 subtriangles, 249,163 line pieces and 262 separately intersected coarse polygons over 27 time samples. Subtriangle budgets close within 1.5 × 10⁻¹¹ m³/s. The polygon and line integrals agree within 2.2 × 10⁻⁸ m³/s. Those checks establish the reconstruction's consistency. They cannot establish that the estimated median transfers agree with the source solver.

The [speed checks](speed.json) caught 69 active reversals among 2,018,470 agreeing half-edge samples before projection. After projection 57 of the remaining 68 were within 500 m of a seaward edge midpoint. The [largest individual discrepancy](locations.json) was near the outer boundary where the source neighbors already pointed opposite ways. Any source comparison must distinguish the two local traces.

The [bounded variant](check_bounds.json) admits the range between opposing traces plus 0.10 m/s and 10% of the smaller absolute speed. Two same-sign traces both faster than 0.10 m/s may not reverse. Changing the common half-edge also changes the two sector budgets by equal and opposite amounts. Every vertex budget remains fixed within 5 × 10⁻¹³ m³/s. This permits local divergence to vary within the control volume, with a worst sector adjustment of 32,876 m³/s. **Do not use these internal velocities as meter predictions.** No active agreeing pair or supported coarse face reversed in the depth-mean checks. Even so, 38 of 236,698 hourly coarse comparisons changed by more than 0.10 m/s plus 10% of the reference speed. No Gate opening exceeded that limit. A simple trace mean removed reversals but raised the Gate score to 20.20 m/h. The circulation-only attempt needed 2,016 fallback vertex-times.

## What happened to the shore?

The two grids disagree over 7.10 km² of the retained 2,059.92 km². [Polygon clipping](clipped.json) recovers all 916 partial cells on their supported footprint, including the previously excluded northern shoulder. We count exposed source-boundary transfers once and cancel three duplicated shared-edge contributions. Independent area and line methods agree within 1.3 × 10⁻⁸ m³/s in the original two median tests. With all six cells the projected bounded Gate residual is 1.59 m/h. This is a comparison of numerical footprints. No new shoreline survey was used.

Under the existing regional criteria, 329.82 km of exposed segments are probable bank and 1.62 km potentially upstream. The bank class alone carries mean net −19 m³/s and mean gross 478 m³/s in the unsealed reconstruction. Abruptly closing the probable bank class increases the clipped interior residual from 0.452 to 0.470 m/h. These provisional boundary roles cannot establish physical leakage or justify passing water through land. The next test needs the actual boundary conditions and timed river inputs.

## Can one current represent all depths?

For net signed water on the sampled source columns, yes. For an object near the surface or the bed, the distinction matters. The [14 hourly profiles](resolved.json) lose only 0.00293% of gross transport when vertically averaged in the middle opening, and 0.02728% across the shoulders. Surface-to-bed normal velocity differences still reach RMS 0.320 and 0.375 m/s, respectively. The result covers one tide sequence.

The [unbounded construction](depth_check.json) adds exactly by layer. Applying the speed limit separately to each layer moved a coarse depth-mean discharge by up to 82.28 m³/s. A common shift or frozen blending coefficient retained the mean but introduced three active fine reversals. The [joint projection](joint_check.json) limits each layer and keeps the total where feasible. In 23 of 1,203,032 shared half-edge profiles, a depth-mean change of up to 0.00475 m/s was necessary. The adjusted method passed all 11,250,732 agreeing active fine checks. Six of 1,352,560 coarse layer samples still opposed the direct trace.

At f004, f008, f012 and f016, the projected deep passage lost 296 PSU·m³/s RMS of salinity-current covariance in the direct reference and 290 in the bounded reconstruction when collapsed to a single depth mean. The corresponding temperature figures are 354 and 345 °C·m³/s. These are transport indices. A temperature flux alone is not heat content. Most of the difference in total scalar transport reflects how much water crosses the opening. Subtracting the discharge difference times a common aperture-mean concentration leaves 21 PSU·m³/s and 30 °C·m³/s RMS there. The four profiles cannot establish salinity or temperature forecast skill.

## One unresolved Delta edge

The [six conflicts](check_circulation.json) are the upper six layers at one 133 m edge near 38.02343° N, 121.80313° W at f012. This edge coincides exactly with the common boundary of two source triangles. Their normal velocities point in opposite directions in 12 of 20 layers. Their depth means are +0.199 and −0.015 m/s. Both signs are relative to a fixed edge orientation.

[Stronger tests](active.json) rule out a correction by internal diagonal fluxes alone. Holding all half-edge means fixed also fails. Allowing the means to change by 0.02664 m/s can restore signs at nearly zero speed. Requiring each of the six direct speeds needs 0.05950 m/s of mean movement and up to 0.266 m/s locally. The resulting mean at the coarse edge is still negative, −0.0365 versus +0.0921 m/s for the direct convention. Inferring this edge from each neighbor's other two raw faces and centered water-level change gives incompatible estimates of −28 and +112 m³/s. All these local adjustments leave the three Gate discharges unchanged.

This demonstrates an ambiguity in the available carrier fields. A later test should use actual time-integrated face discharges or an independent velocity section at the Delta handoff before assigning a direction. No prior or sealed observation entered any of these choices.

## Reproduction

The notebook records the plans before each comparison. The receipt fixes the publication and public checksums. The three private inputs are the frozen 01:15 publication with its versions directory, the matched 04:45 source arrays, and the corresponding geometry and coarse mesh. Use absolute paths. RAW is an owner-only source directory and OUT a separate empty directory. The original NetCDF data are excluded from the repository.

Run from a prepared project environment with the FVCOM plugin, NumPy, SciPy, h5py, Shapely, pyproj and Clarabel. The acquisition command is optional when the checked source is already present. It only requests the fixed public objects and ranges listed in the receipt. It does not use a current forecast as a substitute. The final evidence checks can run alone with the Python standard library in the committed study directory.

```sh
v="$PWD/tools/validation"
study="$v/gate_resolved_faces_20261231"
export PYTHONPATH="$study:$v/native_coast_mortar_20261231:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -BPs "$study/manufacture.py"
# Optional for a new RAW folder
python -BPs "$study/acquire.py" "$RAW" --all
for test in receipt_grid resolved transit check_dual speed clipped depth_check check_bounds joint_check locations check_circulation active
do
  python -BPs "$study/$test.py" "$FIRST" "$DATA" "$GEOMETRY" "$RAW" "$OUT/$test.json" || exit 1
done
python "$study/verify.py" "$OUT"
```

See the [lab entry](../../../docs/lab-notebook/entries/gate-resolved-faces-20261231.json) for the registered stages, controls and limits.
