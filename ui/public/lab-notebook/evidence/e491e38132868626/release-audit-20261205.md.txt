# Science, software and documentation audit — 5 December 2026

This review followed the frozen radar, adaptive-particle and coastal-join studies,
before release. It covers the native engine and bindings, ingestion and publication,
runner interfaces, viewer, notebook and public mathematics. It is a broad audit of
the important paths, not a claim that every line is defect-free. The historical
experiment archives remain unchanged. The final release commits and CI receipts
identify the integrated software; each benchmark retains its own tested sources.

## Cruft and module boundaries

- Removed automatic notebook verdict inference. It could turn “no improvement”
  into a positive badge, or confuse retaining a control with accepting a candidate.
  Every record now has reviewed, explicit physics, prediction and decision metadata.
  Original results and evidence remain intact, with a dated metadata correction.
- Separated notebook presentation CSS/JavaScript from validation, escaping, evidence
  hashing and HTML assembly. Removed an unused section declaration.
- Centralized finite-only EC-to-salinity conversion at the Python publication
  boundary. The native legacy conversion contract remains unchanged; missing
  conductivity no longer appears as zero salinity in channels or junctions.
- Isolated adaptive stepping and its tests from the mesh runtime. Added a small
  frame-painter module that separates drawing invalidation from advancing physics.
- Kept dynamically discovered adapters, registered methods and historical studies.
  Absence of a static caller is not evidence that a configurable plugin is dead.

## Correctness and recoverability

Field element counts are checked **before** insertion into a native time series.
A malformed first file previously poisoned the series, so a later valid retry could
fail. Rejection now leaves prior state intact; cache invalidation follows success.
The WASM constructor rejects incomplete triangle, open-edge and handoff tuples
instead of silently truncating their last values. Regression tests cover valid
retry, existing state preservation and malformed connectivity.

Exact station samples immediately before a missing-data gap remain usable;
interpolation across the gap still remains unknown. Day assembly rejects changed
column counts, incompatible time steps and misaligned starts. ROMS conversion
preserves missing wet velocity and water level rather than inventing zero. Finite
ROMS inputs retain exact output across 32 manufactured combinations.

Notebook downloads are bounded before activation. Its browser workbench now rejects
late responses for a previously selected experiment, renders a loading state for
the current selection, and keeps accessible failure/static-page fallbacks. Eight
JavaScript regression tests cover the race and navigation behavior; the old code
failed the targeted race cases.

## Efficiency: measured, with scope

| Workload | Before | After | What the comparison establishes |
| --- | ---: | ---: | --- |
| Adaptive Richmond, 336 hours, 4,096 parcels | 628.145 CPU s | 204.464 CPU s | 3.07× faster; complete raw replay bytes identical |
| Adaptive Chipps, same duration/count | 636.893 CPU s | 209.680 CPU s | 3.04× faster; complete raw replay bytes identical |
| Default legacy Richmond replay | 29.683 CPU s | 28.825 CPU s | Small single-pair difference; no substantial speed claim |
| Synthetic field assembly, 12 days, 16,000 columns, selecting three | 805.5 MiB peak RSS | 243.0 MiB | 69.8% lower peak memory; output hashes and independent analytic values exact |
| Dense salinity draw-data construction and serialization | 41.939 ms | 25.367 ms | Faster JavaScript preparation on the frozen fixture; not browser FPS |
| Sparse salinity draw-data construction and serialization | 9.031 ms | 5.813 ms | Same limited preparation benchmark |
| Dense plain draw-data construction and serialization | 12.893 ms | 12.719 ms | Essentially unchanged |

The engine samples required node fields together and removes repeated tiny
allocations while preserving arithmetic order. Twelve paired executions retained
byte-identical raw outputs with no fields excluded. The adaptive path remains much
slower than the default and stays opt-in research. Faster numerics are not better
observed transport.

The reader selects needed columns before retaining multiple days' full grids.
Its synthetic single-run elapsed times (1.452 versus 1.413 seconds) do not establish
a runtime gain for a real cycle. The native salinity/publication regression suite
passed 186 tests on compute with an identified existing native binary.

Viewer improvements avoid repeated color conversions and use binary segment lookup
only for long polylines. Blanket binary search was rejected after it regressed the
actual short-channel fixture. The accepted implementation leaves the 553-channel
Delta workload essentially unchanged (2.679 versus 2.682 ms) while improving the
305-vertex case (4.697 versus 3.035 ms). Retained-frame invalidation redraws paused
zoom and newly available geometry without a solver step, coalescing repeated requests.
These benchmarks exclude MapLibre rendering, GPU work, fetching and solver time.
They do not establish an end-to-end frame rate or fix every source of sluggishness.

## Documentation reconciliation

The implementation register, generated maths/parameter/contract pages, specification,
format, assumptions, help and region notes were checked against current source.
The separate website's river, tidal-network and Bay mathematics and architecture
were reconciled as well. Corrections include:

- Default DSM2 versus selectable own hydraulics/EC transport; research assimilation
  and adaptive stepping remain off.
- Well-mixed diffusion drift, actual step clocks and fallback; finite-step storage
  switching is distinct from exact within-step residence.
- Submerged weir head, opening-height limits and different marsh capture/drain laws.
- The 24–24–25 Godin convolution and the wind pseudo-stress terms in field extension.
- Parcel ownership versus section flux versus a complete physical water/salt/heat
  budget. No implication of solved three-dimensional density feedback.
- “Model history” instead of treating past model fields as measurements; display
  certainty weights and a 14-day animation are not calibrated probabilities.
- The Gate's “has been inside” counter includes releases there and records mass at
  first presence. It is not cumulative tidal inflow or current undecayed mass.
- Restored radar availability is not forecast skill. Surface radar and depth-mean
  transport are different operators; assimilating source models need independence
  checks. Mathematical verification requirements are not claims every test passed.

[Current implementation and limits](../current-model.md) is the maintained index.
The public notebook is usable without source access, accounts or JavaScript.

## Release safeguards and remaining work

Both repositories must be merged to `main` before their official deployment.
The static website script now checks remote-main ancestry, a clean post-build
checkout and committed payload files, including when `--no-build` is used. Four
temporary-repository tests cover rejection and acceptance. The Sturgeon runner and
notebook retain their existing main-only guards. Deployments are serialized through
the reviewed runner wrapper and the official notebook helper. Atomic app activation
and native/source backups do not guarantee rollback of every installed dependency;
the notebook edge helper is not itself a cross-process deployment lock.

Open scientific and engineering limits remain explicit:

- The coastal conservation candidate still fails four of 16 gradient screens and
  is rejected. No dye-flushing or observed-current skill gain is claimed for it.
- Adaptive stepping improves some short endpoints, loses other comparisons, and
  is less accurate than the retained 7.5-second fixed-step control in that study.
  It does not establish a better observed spill curve or a 14-day forecast.
- Partial ROMS columns renormalize finite support. Old transformed caches may have
  already lost missing masks; this release does not reconstruct them.
- Legacy traversal limits and unresolved boundary/storage clocks remain numerical
  limitations. The field-based Bay/coast join is not a complete coupled water budget.
- Observation revisions are not all retained as-issued; coherent ensemble and
  operations inputs, independent events and matched controls remain necessary.
- Large viewer orchestration and lifecycle boundaries still merit incremental work.
  Further optimization should measure actual browser/worker/network/GPU costs before
  replacing architecture or lowering physical fidelity.

Detailed benchmark methods, source hashes, failed attempts and reproduction commands:
[native audit](../../tools/validation/particle_adaptive_audit/README.md),
[Python audit](../../tools/validation/python_pipeline_audit/README.md), and
[viewer audit](../../tools/validation/viewer_audit/README.md).
