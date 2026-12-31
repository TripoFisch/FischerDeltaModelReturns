# A separate native transfer for the original Bay field

The [first test](../delta_bay_coupling_20261231/README.md) carried the **change** between the two Delta editions through the Bay. The [second](../delta_bay_linear_depth_20261231/README.md) showed that the original field had its own, much larger discrepancy when water depth varied across a face. This experiment starts over from the original archived velocities. It never imports the first test’s pressure change.

## What did the network supply?

Positive discharge goes into the Bay. At each of the 36 incoming edges, the transport of a linear depth and a linear normal velocity equals the product of the averages plus the product of their endpoint differences divided by twelve, all multiplied by length. Dry portions have zero transport. Sum edges at each of 25 independently identified network crossings. Net RMS sums the 25 signed errors at an hour before taking the root mean square across hours. Units are m³/s.

| Original inputs | Hours | Original net RMS under integrated depth | Native face result | What this tests |
| --- | ---: | ---: | ---: | --- |
| 01:15 reference network and delivered Bay | 336 | 134.852 | <0.000001 | Joint supply and interior response |
| First 43 hours within the Bay source horizon | 43 | 114.928 | <0.000001 | Native-source part of that same issue |
| Following 293 hours | 293 | 137.533 | <0.000001 | Extrapolated part of that same issue |
| 04:45 Sturgeon network and matching published Bay | 45 | 154.620 | <0.000001 | Inlets only, including one separately supported turn |
| Original remapped SFBOFS vectors from that later cycle | 45 | 1,968.686 | Unchanged | Control only, unforced by the matching network |

The two issues are both from 31 December 2026. Hours start after the actual receipt. The independent [signed calculation](mouths.json) includes every channel. This is a numerical comparison to the discharge being imposed. It gives **no ranking against observations or NOAA**. A remapped ocean model has different inputs and boundaries. The second issue lacks a matching coastal archive and does not qualify as another complete mesh test.

## What changed?

Split each wet interval at any sign reversal. Let P be its total positive transport in a mouth and N the positive magnitude moving the other way. For target T, solve P × r − N / r = T for the positive factor r. Applying reciprocal factors leaves the normalized water, salt and temperature distribution in each direction intact. Handle a one-way flow separately and withhold any impossible sign. Where the same-hour speed cap would be exceeded, reduce both directional magnitudes by the same discharge while preserving their difference. This was sufficient in all four affected hours. The quadratic taper remained a synthetic check only.

At 11:00 UTC on 1 January, the later release’s marsh channel 459 had two tiny positive endpoint normals while its matching Sturgeon network asked for negative discharge. In both issued fields the adjacent hour before was positive and the subsequent hour negative. A uniform replacement lost the conditional scalar shape. Reversing the whole supported profile restored it. The strict sign criterion remained failed. The apparent few-second crossing offsets in [reversals.json](reversals.json) are calculations from hourly linear interpolation, with no sub-hour observation or timing claim.

For the 01:15 reference case, route only the **difference from the original integrated transfer** through the 14,899 wet mesh triangles. Each shared face has one signed change, split by original direction. Its water and tracer contributions have opposite signs in the two adjacent cells. The 66 coast interfaces see the same changes in both meshes. The 94 external outlet edges carry the residual reaction. All 3,717 original land boundaries are excluded. No new transport can cross them.

A minimum-energy perturbation on the wet graph minimizes squared velocity changes weighted by moving water area and the distance between neighboring centers through the opening. The bounds on each sign protect tiny currents from unphysical accelerations. Full-width branches and narrow channels may require a larger local speed change than the inlet. A signed cut through a connected component proves a minimum necessary transfer, independent of optimizer. Where that bound alone is insufficient, solve an independent linear program for the minimum possible peak edit at that hour and then minimize perturbation energy under the resulting bound.

## Failures, exceptions and controls

* [Simple candidates](trials.json) failed for different reasons. Uniform scaling around zero made sharp jets. The quartic and degree-six profiles closed the inlet budgets but changed local signs. A two-direction unconstrained least-energy split had 22 unsatisfied reference cases. An uncorrected geometry issue was not enough to explain the sign conflict. Full-precision coordinates and bed depth improved the reference midpoint RMS from 1.929 to 0.113, while integrated RMS remained 136.765.
* The [uniform interior solve](hydro.json) moved local reversals in 418,283 face-hours. Reciprocal weights after that solve failed in 168 hours. The first bounded solve failed at eight hours. Independent primal tests and [geometric certificates](cuts.json) found genuine single-edge capacity restrictions. The [phase test](phase.json) closed the budgets, but insisting on retaining a very small reverse stream produced an artificial local change of 0.849 m/s. A blanket freeze of weak faces disconnected every issue-hour. The inlet-only speed bound failed 121 hours in the original test.
* Of 19 one-way reversal conflicts, all had supporting phase changes in the adjacent forecast hours. The mapped marshes had suitable directional storage on just 12 individual links. These are overlapping capacity checks, so they cannot be added as independent storage. Holding the volume in just two adjacent triangles failed 17 cell-hours. Applying storage to all excessive velocities in the connected reaches required up to 1.08 m of stage and also failed.
* The [final conditional profile](tight.json) permits the 19 forced tidal changes and two additional phase-supported exchanges of both signs. It also permits genuine acceleration in narrow geometry. The strict no-turn criterion and the original inlet-only edit limit remain failed. The latter is exceeded at 118 of 336 final hours. At 03:00 UTC on 3 January, one unsupported reversal required a separate storage hypothesis. The [connected wet area](reach_storage.json) would temporarily hold 6,326 m³ across 57 cells, a 9.12 mm increase, then release it during the following hour. This perturbed stage is a capacity calculation. No level was edited, no marsh capacity added twice, and no observation confirmed the added storage.
* Maximum change declined to 0.05451 m/s. Every hour stayed within the additional one-percent peak and face energy limits. The stored maximum cell imbalance was 0.0000153 m³/s. The largest mismatch of the offshore change was 0.00000137 m³/s. The inherited absolute Bay-to-coast net mismatch remained 147.074 m³/s RMS. Averaging near the existing 15 km seam sections also masks larger opposing differences between individual faces. The study leaves those absolute discrepancies unresolved.
* The [stored readback](archive.json) uses one concentration per transported directional parcel. Incoming water uses its Delta donor, returning water uses the local Bay, and a shared coastal face uses the upwind reach. Offshore exchange uses its existing edge values. An extra storage parcel retains the scalar from its first hour until repayment. Net source minus outlet and stored proxy equals the summed tendency of the cells. It need not equal zero. Salinity times volume flow is in PSU m³/s. Temperature times volume flow is in °C m³/s relative to 0 °C. These are neither salt mass nor thermal power. A tracer integration, observed concentrations and responsive hydrodynamics still have to be tested.

## Compatibility

Keep this as a private **native face transfer**. The original midpoint velocity convention still gives a reference net RMS of 1.929 m³/s. Applying the research direction weights to ordinary midpoint samples would worsen that to 102.313 m³/s. The research archive is not an FDF1 field and the current browser cannot interpret it. Its integrity guard requires the supplied archive digest, exact geometry and source identity, expected timing and a full coefficient set. Missing and inconsistent data return the untouched original. Verification exercised 15 fallback checks. No runtime or public data source uses this trial.

## Reproduction

Use a new empty private WORK directory and the matching MODEL checkout. Keep source paths absolute and the original static mesh timestamp intact. CYCLE is the frozen 20261231T0115Z reference and its versions/ours. PAIR, GEOMETRY and DELTA are the separate 04:45 reduced input archives with original receipts. MESH is the original unrounded mesh.npz. The script checks that it predates the first issue and shares the later static geometry's digest. The two episodes share the same wet geometry and topology. Storage and diffusivity metadata differ between issues. The following commands use Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1 and Clarabel 0.11.1 with the project’s runtime and the preceding paired audit.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$MODEL/python:$MODEL/tools/validation/delta_bay_coupling_20261231"
cd "$MODEL/tools/validation/delta_bay_reference_flux_20261231"
python trial.py "$CYCLE" "$PAIR" "$GEOMETRY" "$DELTA" "$WORK/trials.json"
python precision.py "$CYCLE" "$PAIR" "$GEOMETRY" "$DELTA" "$MESH" "$WORK/precision.json"
python reversal.py "$CYCLE" "$PAIR" "$GEOMETRY" "$DELTA" "$WORK/reversals.json"
python hydro.py "$CYCLE" "$WORK/hydro.json"
python bounded.py "$CYCLE" "$WORK/bounded.json"
python primal.py "$CYCLE" "$WORK/bounded.json" "$WORK/primal.json"
python cuts.py "$CYCLE" "$WORK/primal.json" "$WORK/cuts.json"
python bridges.py "$CYCLE" "$WORK/bridges.json"
python defer.py "$CYCLE" "$WORK/defer.json"
python boundaries.py "$CYCLE" "$WORK/capacity.json"
for kind in phase fragile capped
do
  python route.py "$CYCLE" "$WORK/$kind.json" "$kind"
done
for kind in inlet minimum shape reach_storage
do
  python "$kind.py" "$CYCLE" "$WORK/$kind.json"
done
mkdir "$WORK/frames"
python tight.py "$CYCLE" "$WORK/tight.json" --workspace "$WORK/frames"
python verify_flow.py "$CYCLE" "$WORK/frames" "$WORK/transfer.npz" "$WORK/archive.json"
python mouths.py "$CYCLE" "$PAIR" "$GEOMETRY" "$DELTA" "$WORK/mouths.json"
python audit_reports.py
```

The final command checks synthetic sign and scalar identities and archived evidence without opening a private forecast. Retain the source receipts outside this repository. The compressed transfer is about 32 MB and can be regenerated. The exact byte digest depends on the numeric and compression libraries. Reproducing a historical experiment requires the original issue, never newer observations or the latest forecast.
