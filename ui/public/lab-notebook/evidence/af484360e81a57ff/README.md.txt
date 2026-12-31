# One offshore flow, two different water-budget questions

The issued Bay and coast disagree about water crossing their 66 shared edges. We found a way to give them a single transfer and keep it consistent between hours. That fixes the transfer bookkeeping. It leaves a real problem with how much water the exported cells say they gain and lose. **Keep this method in research.** We have no observed current or forecast-skill result for this experiment.

## What was wrong with the original numbers?

Two simultaneous forecasts are compared by hour within each publication. The first came from the 01:15 UTC issue of 31 December 2026. The second was the 04:45 issue. Their weather and verifying times overlap, so they test repeatability across publications. They are not independent weather events.

| Original quantity | 01:15 issue | 04:45 issue |
| --- | ---: | ---: |
| Complete hourly frames after publication | 336 | 336 |
| Hours before either extension | 43 | 45 |
| Disagreement between the two sides, midpoint rule, RMS | 1.316 m³/s | 1.276 m³/s |
| Disagreement, integrated depth times normal velocity, net RMS | 147.074 m³/s | 164.898 m³/s |
| Bed slope times velocity variation term, net RMS | 147.064 m³/s | 164.835 m³/s |
| Surface slope times velocity variation term, net RMS | 0.218 m³/s | 0.246 m³/s |
| Individual opening mismatch, RMS | 6,715.59 m³/s | 6,316.84 m³/s |
| Opening-hours pointing opposite ways | 6,074 of 22,176 | 5,842 of 22,176 |
| Mismatch after correcting only six section totals, individual RMS | 6,715.47 m³/s | 6,316.84 m³/s |

The two meshes meet on exactly the same bed geometry. Depth at the openings ranges from 7.66 to 68.2 m. The old arithmetic uses the product of the two means. When the deeper side flows faster, that misses part of the transport. For an edge of length L with affine wet depth h and normal velocity u, the missing term is L times the product of the endpoint changes in h and u, divided by twelve. Separating bed and surface contributions reconstructs the disagreement to within 3 × 10⁻¹¹ m³/s. The terms are correlated and their RMS values do not add. Correcting this arithmetic alone leaves most individual opening errors in place because large local differences cancel.

Each issue supplied one 336-sample sequence. The first spans 03:00 UTC on 31 December through 02:00 on 14 January. The second spans 07:00 through 06:00 on those dates. We used all 335 complete intervening intervals per issue. The [verified receipts](sources.json) include exact publication times and input identities. See the [decomposition](attribution.json) and [hourly controls](hourly.json).

## Can both sides share one flow?

Yes, subject to a change in how the two sides handle opposing currents at the artificial interface. The method leaves all 10,550 triangles inside the published Golden Gate boundary unchanged. On each mesh and hour it holds the original integrated discharge on the fastest quarter of interior faces within the deeper half. The rest of the water can respond through connected wet triangles. The outer ocean receives the signed transfer difference. The Delta and land get no additional water.

We preserved the failed steps of the study. Each line counts hours passing the checks named on that line. The screens grow stricter down the table, so these counts are not a forecast leaderboard.

| Trial and check | 01:15 | 04:45 |
| --- | ---: | ---: |
| Protected kinetic projection, supported old outgoing scalar limbs | 3 / 336 | 3 / 336 |
| Bound original active signs and donor direction during the solve | 326 / 336 | 316 / 336 |
| Use the actual upstream wet property trace, retaining active signs | 335 / 336 | 333 / 336 |
| Reconstruct vectors and also check gradients and tangential jumps | 287 / 336 | 271 / 336 |
| Freeze entire cells next to all selected fast faces | 281 / 336 | 264 / 336 |
| Allow a pressure turn only at opposed artificial contacts | 288 / 336 | 273 / 336 |
| Keep the shelf's higher transport moments | 302 / 336 | 296 / 336 |
| Weight the pressure response by relative shear | 325 / 336 | 320 / 336 |
| Enforce the velocity and gradient limits inside the pressure solve | 335 / 336 | 336 / 336 |
| Use the exact speed certificate for the one unresolved hour | 336 / 336 | 336 / 336 |

The one-way, impedance-only and long-wave alternatives balanced the added water but changed fast paths. Constraining directional donors uncovered 30 failed moments across the two forecasts. Independent wet-cell cuts verify their infeasibility. Counterflow bookkeeping needs the same paths. Multiplying a vanishingly small donor stream can require millions of times its previous flux. In a fresh contact formulation the upstream water property is available at the wet face, even when the old velocity was directed into that side. Preserving every active sign still failed four times. At one extension frame on 3 January, loosening the sign condition further, freezing the entire shelf interior, changing higher moments, and adding a local circulation all failed. The obstacle was a sufficient speed bound on the displacement alone. Bounding actual speed with the original threshold passed that frame.

The final hourly method changed the direction on one side of an already opposed contact 158 and 112 times, respectively. In the source-supported portions these counts were 23 and 7. It reversed no other originally active face. Here active means a prior absolute normal speed over 0.1 m/s. On 12 and 15 opening-hours a previously active side came to a stop. These are unverified changes at an artificial boundary. The near-channel velocity vector can still change by up to a bounded 0.236 and 0.206 m/s beside a protected face even while its normal discharge stays fixed. Do not describe the whole channel field as unchanged.

### How the reconstruction works

The simultaneous pressure solve minimizes added kinetic disturbance on the connected dual graph. Each edge has resistance equal to the travel distance between a cell center and the edge divided by wet area. Each side of a shared edge contributes its own resistance and original target. A closed group must balance without a source. The velocity comparison uses each mesh's own original speed and spatial-gradient maxima. The maximum velocity and gradient may at most double. Interior tangential jumps may be no larger than the original peak speed. At the interface we use the larger of the two original peaks.

A constant vector transport correction in a triangle can satisfy all three integrated normal changes when the added divergence vanishes. The lower-gradient shelf keeps the nonconstant part of its original quadratic normal transport. At the opposite edge the remaining zero-mean normal variation is supplied by the rotated gradient of a local cubic streamfunction. Its added normal water transport vanishes on the other edges. Reconstructing velocities by nodal averaging would lose this property. The resulting normal water transport is single-valued even where the two original heights differ. The tangential velocity can jump. We split the shared quadratic at every zero and integrate the upstream scalar trace on each piece. This provides a paired flux of salinity and temperature proxies. It does not advance a new scalar field or establish salt, heat or dye accuracy.

We used positive rational Bernstein bounds for the velocity and derivative throughout each changed triangle. The slope and tangential limits are approached very closely. At one hour the new coastal vector speed reached 1.539 times the original peak. Integrated face-average peak speeds did not increase. Both numbers matter.

### Between forecast frames

Interpolating hourly transport changes linearly would still miss 4.04 and 4.33 million cubic metres cumulatively over the two windows. Water level and velocity each vary linearly, making their product quadratic in time. We solved a second wet pressure problem for just the midpoint product defect and multiplied the response by 4s(1−s), where s is the fraction through the hour. No endpoint changes. A positive spacetime polynomial bound checks all intermediate times, with separate direct checks at quarter hours. Every complete interval passed. The largest additional cell imbalance was below 9.4 × 10⁻⁹ m³/s and the largest boundary error bound below 1.5 × 10⁻⁸ m³/s. A fast face selected at both ends of an interval kept its normal flow throughout. When a face entered or left the selection, the normal edit could reach an upper bound of 0.134 or 0.105 m/s. See the [continuous results](interval.json).

## Do the cells themselves now balance?

No. The successful construction preserves existing local divergence. We independently compared each original triangle's depth storage change with its integrated outward flow. On the receiving coastal shelf immediately adjacent to the interface, the area-weighted RMS residual expressed as depth per hour is 7.26 m/h and 8.08 m/h. This is an accounting discrepancy on the exported mesh. It is not an observed change in sea level. The deep coast carries only the top 100 m at 932 of 1,217 nodes and may exchange through its lower boundary. The [separate shelf inventory](shelf.json) keeps this ambiguity visible.

When we required actual water-storage balance on the fully represented shelf and eligible Bay exterior, holding all persistent fast paths produced disconnected groups with nonzero demand on **334 of 335 intervals in each issue**. In both cases the worst obstruction was triangle 9820 near the Golden Gate, in the hour ending 23:00 UTC on 6 January. The deficit was about 18,300 m³/s in the extrapolated forecast. A calculation independent of the pressure objective bounds the largest compulsory change in fast normal speed below by about 0.130 m/s. Storing the imbalance at the same footprint would have implied less than zero water in 743 and 737 component-hours. This excludes storage alone under the stated assumptions.

Freeing exterior fast paths closed the water equations on all intervals but changed protected transfers, produced active reversals and increased the maximum speed. Moving the fast paths as little as mathematically possible transferred too much disturbance to slower channels. Closing only the shelf while holding the Bay fixed passed all interval checks on just 88 and 101 hours. See [storage feasibility](actual.json) and the [independent capacity and storage bounds](capacity.json).

### Is the mismatch introduced at publication?

The second issue retains a matched archive of 45 coarsened input hours before extrapolation, giving 44 complete intervals. On the cells incident to the Golden Gate cut the depth-equivalent RMS residual measured 109.86 m/h before publication and 109.45 after it. Using depth over the same fine-element footprint as velocity lowered it to 106.13 but worsened the previously selected cell, from 104.28 to 115.70. Taking each retained vertex's own depth increased the residual on every mask. This selected site is exploratory. The matching original forecast did not cover 6 January. The [input comparison](remap.json) concerns fields already remapped to a coarse mesh. It does not score or diagnose NOAA's full source solver. The next test should conserve resolved normal transport before averaging velocities.

## Reproduction

The public aggregate review needs Python only. In this directory run `python verify.py`. It checks the frozen denominators, prior failures, physical thresholds, control identities and the separate storage veto. `manufacture.py` exercises seven small constructed cases without observations. The latter requires the repository's numerical dependencies and the validation modules below.

A full replay requires private frozen source copies. The first argument is the two-edition 01:15 cycle. The next four are the 04:45 Bay source and issued files, Bay topology, Delta receipt including matching Bay quality and publication index, and the later coastal receipt including the remaining Bay days. The hashes are enforced in the source readers. Do not use a running archive with newer days. In a prepared repository environment with NumPy, SciPy, Clarabel and the project runtime, run from the repository root. Here `OUT` is an empty output directory and the five absolute input variables point to the frozen folders.

```sh
v="$PWD/tools/validation"
study="$v/native_coast_mortar_20261231"
export PYTHONPATH="$study:$v/delta_bay_reference_flux_20261231:$v/delta_bay_linear_depth_20261231:$v/delta_bay_coupling_20261231:$PWD/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -BPs "$study/manufacture.py"
for task in receipts attribution shelf remap hourly donor vector turn cones pinch curl exact actual capacity interval
do
  name="$task"
  if [ "$task" = receipts ]
  then name=sources
  fi
  python -BPs "$study/$task.py" "$FIRST" "$DATA" "$GEOMETRY" "$EXTRA" "$COAST" "$OUT/$name.json" || exit 1
done
python "$study/verify.py" "$OUT"
```

Numerical checks are for double-precision research outputs. No new operational field was written, encoded to the browser format or scored against meters. The independent [notebook entry](../../../docs/lab-notebook/entries/native-coast-mortar-20261231.json) links the registrations and negative results.
