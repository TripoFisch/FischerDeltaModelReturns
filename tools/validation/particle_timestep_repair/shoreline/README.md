# Shoreline displacement and premature reflection truncation

Two manufactured trajectory failures were reproduced before changing the
particle geometry walker. Both arise in `mesh/geometry.rs`; no timestep,
velocity, diffusivity, storage setting or release parameter was tuned.

1. Each land reflection used to translate the parcel toward its triangle's
   centroid by one millionth of the displacement to that centroid. The
   translation was additional to the reflected residual, changing its endpoint
   and adding an arbitrary tangential drift dependent on the mesh geometry.
2. A move stopped after its ninth land reflection, discarding the remaining
   distance even when a narrow reflecting channel admitted the complete path.

The correction continues from the exact contact point and retains the reflected
residual. It removes the separate nine-reflection cutoff while retaining the
existing 10,000-iteration bound on the complete triangle traversal. The unused
centroid helper was removed; one existing test now calls the identical public
`triangle_centre` method.

## Measurements

| Manufactured case | Before | After |
| --- | --- | --- |
| One reflection: expected endpoint `(30, 4)` m | `(30.00005, 4.0000066667)` m | Exact to the declared 1 nm tolerance |
| 25-reflection narrow channel: expected x = 30 m | x = 23.500235 m; residual truncated | Complete endpoint within 1 nm |
| Four-hour constant shore-directed current; alongshore error at 60 s | +1.187051 m | 0.0 m in recorded double precision |
| Same, 30 s | +2.373803 m | 0.0 m |
| Same, 15 s | +4.746412 m | 0.0 m |

All five new regression tests fail with the old walker. They pass with the
correction. Tests include exact corner contacts, grazing paths, rotation by
0.37 radians, translations to `(2,000,000, -3,000,000)` m, and path subdivision
at 60/30/15 seconds while carrying the physically reflected direction. The
reflected-box oracle is the analytic triangular wave in each coordinate; it
does not reuse the production intersection method.

All **99 compute tests** pass, including existing stranding, sea exit and
handoff tests; focused compute Clippy passes with warnings denied. This is
implementation and analytic verification, not observed spill validation.

## Reproduction and provenance

`evidence/source-before.tar.gz` contains the isolated source snapshot before the
fix, with the initial three new tests. `geometry-before.rs` and
`geometry-after.rs` contain the exact five-test control and corrected files.
`execution.json` records their hashes and exact final commands/log hashes.
The source snapshot's runtime code was compared with main `2dc34bb` when
packaging. Its geometry includes the initial three test additions. It also
captured the parallel storage agent's initial `cfg(test)` additions in
`parcel.rs` and `tidal_storage.rs`; their runtime code is unchanged. Those
dependency test modules are not compiled by the compute-only test command.
`source-provenance.json` and `snapshot-test-additions.patch` retain this detail.

Run with Python 3.12+ and Cargo (use a fresh output directory):

```text
python tools/validation/particle_timestep_repair/shoreline/reproduce.py NEW_DIRECTORY
```

Add `--offline` when Cargo's dependencies are already cached. This extracts
the retained source, replaces only the declared geometry file and identical
existing test helper call, and checks the five expected old failures followed
by all 99 corrected compute tests and strict Clippy. It stores new execution
logs; it does not edit the main checkout. `manifest.json` hashes every evidence
file. `evidence/verify.py.txt` preserves the original compute-specific launcher.
The portable reproducer was then run from this package in a second fresh source
and target directory: all five old failures, 99 corrected tests and strict
Clippy were reproduced. Its exact logs/receipt are under
`evidence/public-reproduction/`; that run used 66.380 CPU seconds and about
179.2 MiB peak memory under the same one-CPU/3-GiB/no-swap cap.

The final compute verification used one CPU equivalent, a 3 GiB memory cap,
zero swap and one Cargo/numerical thread under `fdmr-research.slice`. It used
54.883 CPU seconds and approximately 173.5 MiB peak memory. Earlier failed
integration attempts are retained: attempt 1 had an unused centroid helper
Clippy failure; attempt 2 removed it before updating one existing test call,
causing a compile failure. Both were corrected without changing the physical
fix or acceptance tolerances.

## Limits

These tests prove removal of artificial displacement and premature truncation.
They do not establish that these defects explain the large Richmond/Chipps
dye differences; that requires the separately declared matched field replay.
Constant advective forcing into an impermeable shore still has finite-step
normal reflection oscillation. No claim of a new physically impermeable source
velocity field or fully converged long particle paths follows. The existing
10,000-traversal safety bound still holds a parcel at its last valid position
if exhausted; ordinary manufactured cases do not exhaust it.
