# Viewer code and responsiveness audit, 5 December 2026

This audit fixes display work without changing physical integration, colour
scales, particle membership, mesh thinning, parcel caps or simulated time.
The baseline is Git `c5dd86ac3bc10a12fb922833eab9e1398884eeaa`.

## Changes and measured results

Fixed-palette RGB components and byte-to-hex strings are reused rather than
parsed/formatted for every particle. Only the finite fixed palette is cached;
interpolated field colours do not accumulate. Detailed polylines use a lower
bound search which preserves the incoming segment at bends and repeated
vertices. Lines shorter than 64 vertices retain the original scan: the first
attempt using binary search everywhere slightly slowed the real Delta network.
That unsuccessful attempt is retained as `benchmark-all-binary-attempt.json`.

Final medians below are milliseconds. All 14 cases compare exact output before
timing, warm up both implementations five times, then retain 30 samples each in
alternating order. Allocation and garbage collection are included. The published
network fixture has 553 channel lines; the dense frame fixture is synthetic.

| Drawing work | Before | After |
| --- | ---: | ---: |
| Coloured 3,000 particles | 1.816 | 0.687 |
| Coloured 30,000 particles | 20.092 | 6.848 |
| Placement, 30,000 particles on 305-vertex line | 4.697 | 3.035 |
| Placement, 30,000 particles on published Delta lines | 2.679 | 2.682 |
| Sparse salinity frame, GeoJSON and serialization | 9.031 | 5.813 |
| Dense salinity frame, GeoJSON and serialization | 41.939 | 25.367 |
| Dense plain-water frame, GeoJSON and serialization | 12.893 | 12.719 |

The frame cases execute the actual `drawFrame` function, capturing its source
writes and serializing the resulting GeoJSON. Each contains 3,000 river flow
particles, 3,000 or 30,000 mesh flow particles, and 8,000 mesh parcels drawn at
the unchanged 4,000-parcel cap. Both variants use identical inputs and zoom.
**These are drawing-data CPU timings, not MapLibre rendering, solver, network,
end-to-end responsiveness or FPS measurements.** Coloured dense-frame work is
about 40% faster here; real-world frame-rate improvement remains unmeasured.

`FramePainter` stores the latest frame and refreshes it on zoom completion,
map load and newly loaded geometry. A paused view can now adapt its existing
particle thinning to the new zoom without requesting a model step. Repeated
invalidations coalesce; a new model frame cancels a redundant queued redraw.
Tests exercise this actual controller with a deterministic animation clock.

The past timeline label now reads **model history**, not **measured**, and its
help separates model fields from station observations. The existing mouth label
already says "has been inside ... (includes releases there)" and is retained.
The ledger sums mass at each parcel's first recorded inside presence; repeated
crossings do not add it again, and later decay does not subtract from this
historical total. The interface comment now records that definition. The obsolete
`drawNetworks` documentation fragment was removed; no broad deletion or speculative
UI redesign was performed.

## Coverage and remaining problems

The source review followed App frame scheduling, display controls, geometry
loading/placement, map source construction, palette conversion, flood state,
seabed/charts/overlays, typed worker messaging, file-window handling, and the
editor/review/help entry points. Worker computation and transferable buffers are
already separated from drawing. Editor and review pages were inspected at their
architecture/event seams; this is not an exhaustive proof of every UI branch.

Remaining candidates include complete component-unmount cleanup of animation
and worker lifetimes, deduplicating concurrent seabed tile decodes and releasing
temporary image bitmaps, and profiling MapLibre source serialization/worker
updates on actual devices. Mesh point lookup still scans triangles for clicks.
Editor pointer hit-testing runs on every mouse move. Large App and worker modules
remain useful future decomposition targets. None was changed without measured
or bounded validation in this pass. The plain-water path shows almost no timing
improvement; the main gains are in coloured fields.

All 30 UI tests pass; `svelte-check` reports zero errors and warnings; Vite build
passes using the final audited WASM package (SHA-256
`6aefe8deb9ad90a85e9bb54fef94b9cee28622752d3a6294079a6e63bf89281e`).
Vite reports existing configuration/default-Svelte/chunk-size warnings.
The local browser connector was unavailable and native browser selection hung
until interrupted. No visual/browser interaction pass or FPS claim is made.

## Reproduce from public files

Extract `public-package.tar.gz` into an empty directory. It contains baseline
and candidate UI source snapshots, the profiling CLI, geometry fixture, all
retained timings, checks and this README. With Node 22.13 or newer:

```sh
cd ui
node tests/benchmark-viewer.mjs --baseline-dir ../baseline --geometry ../inputs/public-geometry-delta.json --output repeat.json
node --experimental-strip-types --test src/ui/reach.test.ts src/ui/layers.test.ts src/ui/framePainter.test.ts
```

No web service, native model, npm dependency or production state is needed for
those measurements. Timing varies by machine; exact output equality must pass.
The optional `ui/tests/serve-review.mjs` in the repository is a loopback-only,
read-only data proxy for a future full browser review, not used as evidence here.
For complete type/build checks, use the full repository with npm dependencies
and freshly generated WASM, as recorded in `checks.json`.

`manifest.json` binds all public artifacts. Benchmark path metadata is changed
to the archive's relative paths only; numerical samples and source hashes are
unaltered. Both original raw timing files remain in the workspace outputs.
