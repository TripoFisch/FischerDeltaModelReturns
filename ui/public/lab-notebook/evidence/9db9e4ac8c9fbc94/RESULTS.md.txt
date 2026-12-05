# Nearshore join repair: valid transfers, unchanged seven-day Gate fractions

The repair removes a demonstrated geometric defect off Pacifica. Previously three Bay transfer edges had no receiving coastal water: native handoffs preserved mass by relocating dye roughly 575–2,080 m at their midpoints. After retaining five existing Bay-source water triangles, all 66 new join edges receive dye at the actual point, with zero relocation at the midpoint and 1 m and 150 m into the coastal side. The complete Bay and coastal meshes have **zero positive-area overlap** before and after.

This is a geometry and transfer-validity improvement. It is **not demonstrated forecast-skill improvement**. In all 64 matched release/phase/seed/mixing pairs, seven-day model-Golden-Gate current-outside, ever-exited and ever-returned fractions are unchanged. Later offshore effects are small and mixed. On strictly identical geographic points, carried-current discontinuity is slightly worse, and a deterministic zero-diffusion control is sensitive to encoding-scale field changes. Those limitations remain part of the result.

![Exact serialized geometry before and after the nearshore ownership repair](evidence/nearshore-repair.png)

## What changed

The prior coast generator discarded two disconnected triangles after its earlier stitching checks, losing three requested edges. The production repair grows Bay ownership only across the offending edge into an adjacent triangle of the existing full Bay source mesh, then rebuilds until the receiving coastal mesh is connected and complete. It restores source triangles 934, 1718, 1720, 2847 and 2848: **1,568,789.576 m²**, with four additional full-source Bay nodes. It does not enlarge the 5 km native receiver search radius or simply keep a disconnected coastal patch.

The Bay has 12,656 triangles and 8,170 nodes after repair, compared with 12,651 and 8,166; the coast has 2,243 triangles rather than 2,239. All additional carrier values use actual frozen source fields and the unchanged correction method. Source geometry and existing coastal interpolation remain coarse approximations; the restored model water is not a new shoreline survey or independent bathymetric validation.

The experiment uses baseline commit `890bac2`, which already contains the network ownership/reflection repair. Geometry implementation was frozen separately; the final production integration is commit `af6604a6657da0e479aac2bc36deac5eb7063819`. Frozen executed script hashes and the production geometry overlay receipts, rather than a retrospective claim that every script came from that later commit, identify what was tested.

## Controls and support

The [plan](plan.json) was declared at 2026-12-05 04:11:05 UTC, before repaired replay outcomes, SHA-256 `ece296220a1c1d0e24f7befb38b21fa5de330d4c7ecf4abb889fcf0593208224`. Four previously declared physical proxy locations were retained: Chipps triangle 379, Sacramento channel 434 at the existing cut plus 500 m inside the Delta, deep Richmond triangle 7168, and Gate-inside triangle 8101. Exact user click coordinates are unavailable: these repeat the prior study, not the exact browser run. The withdrawn approximate Richmond eddy example is excluded.

Each branch uses four November 21 UTC phases (00, 06, 12 and 18), three seeds (2027–2029), and 4,096 equal-unit-mass conservative dissolved parcels. There are also four-phase, seed-2027 advection-only controls at all four sites. Network dispersion is 50 m²/s and mesh fallback diffusivity 1.1 m²/s in the diffusive cases, with the existing node diffusivities and storage enabled. Existing node diffusivity values are held exactly; new nodes use the unchanged physical formula over the same 337 source hours. Production publication may recompute diffusivity over its full publication horizon.

The three primary branches are archived fields, reconstructed old geometry, and reconstructed repaired geometry: **192 selected cases**. All stop at the same absolute endpoint, December 5 00 UTC. Thus the four phases have 336, 330, 324 and 318 hours respectively; all have complete common 72- and 168-hour panels. No endpoint holding or unsupported extension is used.

The original full Bay cached fields and the original SFBOFS forecast cycle `20261204T2100Z` and WCOFS forecast cycle `20261204T0300Z` were captured read-only. The previously omitted WCOFS forecast files restored the production spline support and resolved the earlier December reconstruction discrepancy. Across all 337 knots, maximum unchanged-reconstruction differences are 2.69×10⁻⁵ and 2.18×10⁻⁵ m/s for Bay u/v and 2.77×10⁻⁵ m for level; coastal differences are below 2×10⁻⁵ in these units. All pass the frozen 10⁻⁴ tolerance. This is field parity at encoding scale, not a guarantee of exact long particle trajectories.

At 04:28:32 UTC, before inspecting repaired-versus-control outcome values, a [declared amendment](control-amendment.json) removed a donor-encoding asymmetry. Historical publication parity correctly used the archived quantized Bay donor; the causal old/new comparison must use rebuilt F32 Bay donors on both sides. The 64 reconstructed controls were repeated with that symmetric recipe. The original 64 asymmetric controls remain archived, making **256 executed cases**. Seventy files in the archived and repaired branches were verified byte-identical across this amendment. The symmetric old-coast control reaches a maximum 2.903×10⁻⁵ m/s difference, still passing the original 10⁻⁴ field-parity tolerance; the smaller coastal values above refer to the historical-donor parity control.

## Measured results

| Check | Old reconstructed geometry | Repaired geometry |
|---|---:|---:|
| Requested coastal receiver edges directly received at midpoint | 62/65 | 66/66 |
| Directly received 1 m and 150 m into coast | 62/65 each | 66/66 each |
| Maximum midpoint relocation | 2,080.435 m | 0 m |
| Direct Bay containment 1 m and 150 m on Bay side | 65/65 each | 66/66 each |
| Whole-mesh positive-area overlap | 0 m² | 0 m² |
| Largest segment discharge residual, 337 knots | 0.007020 m³/s | 0.006379 m³/s |
| Carried-current jump RMS, same 63 nodes × 337 knots | 0.170498 m/s | **0.170871 m/s** |
| Carried-current jump 95th percentile, same support | 0.328866 m/s | **0.331422 m/s** |
| Largest carried-current jump, same support | 0.698762 m/s | **0.716215 m/s** |

The archived-field segment-flow residual is 3.18 m³/s, largely reduced by the unchanged F32 reconstruction. That reduction is **not credited to the geometry repair**. The relevant geometry comparison is 0.007020 versus 0.006379. The all-node RMS on each branch's own seam would misleadingly suggest a decrease because four points were added; the table uses exactly the same 63 geographic points.

The carrier here is the dissolved tracer's Bay depth mean and coastal upper-100 m mean, reverting to full depth in shallower water. This is distinct from the 2 m surface operator used by the earlier radar check. Neither matching segment flow nor the radar comparison demonstrates pointwise continuity of this carrier, and this repair does not create conservative ambient salt/heat exchange or density feedback.

| Release | Day-7 mean current outside model Gate, symmetric control | Repaired | Paired change at December 5 endpoint, diffusive cases |
|---|---:|---:|---:|
| Chipps | 0% | 0% | 0 percentage points |
| Delta/Sacramento cut | 0% | 0% | 0 percentage points |
| Deep Richmond | 26.329% | 26.329% | −0.1404 points; range −0.8789 to +1.1963 |
| Gate inside | 46.708% | 46.708% | +0.2035 points; range −0.5859 to +0.9766 |

The day-7 means pool 12 phase/seed cases per site. Every individual paired day-7 value is unchanged, including all 16 advection-only controls. The endpoint comparisons have identical support within each pair, but different ages across release phases as stated above; they are not a common-age 14-day score. Chipps and Delta paired outcomes remain unchanged through their complete supported runs. All advection-only repaired-versus-symmetric outcomes remain unchanged.

At the endpoint, diffusive Richmond gross coastal entries/returns fall by approximately 404/403 parcel-equivalent mass units on average; Gate-inside gross transfers fall by approximately 630/630. These are repeated transfers and may exceed released mass; they are not unique exported fractions. Mean coast-current differences are approximately −0.0102 percentage points for Richmond and zero for Gate, with individual changes of either sign. No parcel reaches the exterior model boundary in any of the 256 runs.

**Precision sensitivity matters.** In the four Richmond zero-diffusion phase controls, archived day-7 outside fractions are `[0, 0, 0, 0]`, while both rebuilt branches give `[0, 0, 0, 1]`. One deterministic 18 UTC trajectory flips, changing the phase mean from 0% to 25%, despite passing the field-parity tolerance. Coincident no-diffusion particles all follow the same path; they are not 4,096 independent realizations. This exposes trajectory sensitivity and prevents treating tiny carrier errors as harmless for a single long deterministic path. It is not a benefit of the nearshore repair.

Even diffusive cases have encoding/reconstruction sensitivity: the Gate-inside day-7 rebuilt-minus-archived mean is −0.4842 percentage points and the endpoint mean is −0.8687 points, exceeding the small repair effects. Richmond's day-7 rebuilt-minus-archived mean is +0.02645 points, with individual differences from −0.8301 to +1.5381. The small geometry-induced tail differences must therefore not be interpreted as calibrated physical improvement.

## Accounting, interpretation and decision

An independent agent recomputed **83,712 hourly ledgers across all 256 runs**: exact closure, zero lost-at-join, zero unsupported transfers and zero exterior mass. It also reproduced 950,400 primary score/curve scalars and 9,216 summary/contrast scalars exactly. Four focused native-backed tests check unequal support rejection, nonfinite/parity tolerance, node/state/mixing remapping, and exact F32 control writing.

The final supported-location versus exterior-bookkeeping qualification adds 63,360 exact metric checks. A second independent audit separately confirms 206,016 checks on the original summary, including complete component-water and fate accounting. [Final independent audit and hash receipt](evidence/independent-replay-audit.json); [second audit](evidence/replay-independent-audit.json).

“Current outside” means supported parcel positions in the Bay outside its mouth classification plus the coastal mesh. Exterior loss is reported separately and is censored afterward. “Ever exited” and “ever returned” are cumulative unique-tag events at 300-second sampling, using the existing Bay triangle mouth classification, not survey-exact continuous line crossings. Bay–coast handoff is farther offshore and is a different event. No permanent-export probability follows from these diagnostics.

Retain the geometry repair because it removes kilometre-scale relocation and enforces complete receiving water without overlap. Do not claim improved environmental flushing or offshore current accuracy from these runs. The next scientific problem is the surviving carrier-current discontinuity and sensitivity of long deterministic trajectories, alongside observation-matched coastal transport tests. Keep the pre-existing Bay/Delta ambient-constituent coupling limitation explicit.

The controlled branches use F32 fields and retain existing node diffusivity to isolate geometry. Normal production publication uses its usual field packing and recomputes diffusivity over the full horizon. Encoding effects exceed the small tail changes, so these controls do not promise the same live dye-path fractions after publication. The geometry receiver improvement does apply to the actual serialized geometries tested here.

## Evidence and reproduction

- [Complete primary comparison and every fixed-case panel](evidence/results.json)
- [Unchanged source reconstruction parity](evidence/reconstruction-parity.json), [symmetric build receipt](evidence/build-receipt.json)
- [Whole-mesh overlap and common-node currents](evidence/geometry-metrics.json), [native receiver summary](evidence/native-receive-summary.json)
- [192 primary raw trajectories, frozen scripts, geometry and receipts](evidence/primary-scoring.tar.gz), [64 retained diagnostic trajectories](evidence/diagnostic-scoring.tar.gz), [all archive member hashes](evidence/archive-manifest.json), [measured resources and failures](evidence/execution-receipt.json)

Canonical compute directory: `/srv/fdmr-compute/research/nearshore-join-20261204g`. Public primary and diagnostic archives are 6,652,490 and 1,717,997 bytes, SHA-256 `eddfacf096261a7a49601f288e6db840d4677b9fd6f904c6008def66688a5241` and `f362aac1bad25a9e9af465fd3a0d814aaed7a4372f97563b7b3c142606486024`. They partition every member of the original complete scoring bundle, whose retained SHA-256 is `aa489951709272e46e9303de4ed643d5cbad27c0e681f22fed4d3b4eea102c18`. The separately retained carrier bundle is 98,668,427 bytes, SHA-256 `ae13fd3bea01c25ae5bb97b398451fb55418694f9e2b5820a2d64e84530460b4`; additional raw source caches are SHA-256 `12715ca5240841b34c2cc496ecf437e7a064993ca054693520af38aa60fceb99`.

Run order is `capture.py`, `reconstruct.py`, `build_branches.py`, `prepare_replays.py`, `launch.py`, the declared symmetric-control amendment, then `score.py`, `geometry_metrics.py` and `run_native_probe.py`. Exact executed variants and command paths are retained in the archive. The two parallel replay batches used approximately 2.91 CPU-hours total; individual process concurrency was capped at 24, memory at 32 GiB, and the shared research slice at 24 cores/56 GiB. The parent restored the normal worker immediately afterward and kept GEFS active throughout. Serialization/name-shadowing/environment failures are retained in the execution receipt; none caused a gate or physics parameter to be relaxed.
