# Published solver transport implementation plan

> **For agentic workers:** Use superpowers:executing-plans to implement each slice with regression tests and independent review.

**Goal:** Publish the selectable `ours` version directly from our solver's channel and flooded-ground water and our transport block's EC.

**Spec:** GitHub issue #227, including the region's ground and carried river, flooded-cell geometry, and dry-block memory.

**Architecture:** Preserve the default DSM2 forecast. Build the selectable version from `transport.state` and `transport.reach`, with the same channel, node, pool and link ordering in fields and viewer geometry. Keep comparison diagnostics distinct from publication.

**Tech stack:** Python/NumPy, native Saint-Venant solver, existing transport block and published FDF format.

## Constraints and findings

- `shadow.run` currently writes a tidefile and invokes QUAL; `publish_version` delegates to the DSM2-only `delta.publish_run`.
- `qual_driver.on_shadow` builds `grid(tidefile)`: it does not yet use `solver_grid` for added river channels and flooded basins. A State containing basins alone is insufficient.
- `transport.reach.write` writes field arrays and logical connectivity, but its geometry lacks map coordinates. It is not by itself a viewer-ready replacement.
- Both stepped solver paths allocate every flooded cell and face at every record, even when the entire block stays dry. `state.from_solver` also copies those zeros.
- Preserve mass and face-flow signs, channel ordering, hourly/day-file alignment and explicit quality provenance. No live deployment before native tests and a runner replay.

## Slice 1: dry-block histories

Files: `tidal_network/__init__.py`, `dsm2/operate.py`, `transport/state.py`, `tests/test_block_water.py`.

- [x] Add failing tests for a never-wet block, delayed wetting, initially wet ground, nonzero face passage with zero ending volume, and conversion to transport State.
- [x] Add `BlockWater.empty(records, cells, faces, dtype)` and `record(index, held, passed)`. Initially represent zero histories as broadcast views; allocate writable history only on first nonzero value. Keep the existing array interface and all earlier zero rows.
- [x] Use this recorder in both stepped solver paths, preserving the cumulative-face-count differencing in double precision.
- [x] Keep broadcast zeros through `state.from_solver` rather than expanding them during dtype conversion or flow calculation.
- [x] Run recorder tests locally and native flooded transport tests in CI; review the diff. PR #230 merged with 883 Python tests passing (one deselected), Rust, UI and seam checks green.

This slice avoids histories for never-wet blocks. It does not drop records from a block that wets and later dries, because its earlier flux and salt history remain necessary.

## Slice 2: transport on the actual shadow network

Files: `shadow.py`, `qual_driver.py`, existing river/ground adapters and transport tests.

- [x] Add the region's carried rivers and date-appropriate ground before creating the shadow solver; compare only the common DSM2 channels.
- [x] Construct the transport grid from the solver network with operated gates merged, boundary flow ordering checked, and dispersion assigned to added river channels.
- [x] Transfer the pre-window transport state to the expanded grid by identity, including initial flooded-cell water and concentration; test mass at the transition.
- [x] Run the transport block on the solver State and record its mass checks. Do not silently substitute QUAL results on failure.

## Slice 3: viewer-ready publication

Files: `transport/reach.py`, a focused runner publication module, `shadow.py`, geometry and version tests.

- [x] Build channel coordinates, nodes, original pools, flooded-cell pool water points and face junctions in precisely the field writer's ordering. Cover the added river channels and handoffs without duplicate drawing.
- [x] Write channel and pool quality fields from our transport; publish correct time coverage, certainty, provenance, and available quality fields. Do not advertise unsupported temperature/sediment fields.
- [x] Stage a complete version directory before updating `latest`; verify that publication failure leaves the previous version usable.
- [ ] Exercise dry, wet, river-extended and failed publication cases in native tests; replay a 21-day runner window and compare memory, runtime, mass, EC and visible geometry before deployment.

## Review focus

Delayed wetting must retain the first exchange; dry ending volume can still have nonzero passage. Added channels must not misalign tidefile-era state. Date boundaries must not offset quality from flow. A failed optional version must not disturb the default forecast. Geometry indices must agree with the tracer's indices.

## Execution record

2026-12-02: Slice 1 recorder tests failed before implementation (missing factory) and pass after it: five tests, no native-module placeholder. Added a native never-wet solver/conversion test for CI. Existing flooded transport tests exercise wet-block conservation. Module seams, reference consistency, parameters and whitespace checks pass locally. Full native validation runs in the PR CI.

2026-12-02: Slices 2 and 3 implemented with identity-based conservative restart, explicit new-water salt accounting, UTC-quarter sampling, direct FDF/EC publication, geometry-aware version handoffs and atomic publication. Local pure-Python regression tests pass with import-only placeholders for unavailable Windows/native modules; native CI and the runner replay are tracked separately.
