# Storage transitions: probability fixes and unchanged-data river comparisons

Two transition laws had a finite-step bias. Both now reproduce their stated
continuous mass-balance model. This is a physical/numerical correction, not an
explanation by itself for the Richmond trajectory sensitivity.

The [comparison](evidence/comparison.json), [native execution receipt](evidence/river-execution.json)
and [40-file manifest](evidence/manifest.json) preserve every direction of change.
The old implementation is main `2dc34bb2fc28093448d2b067b0e14636956432ee`.
The repair changes only two mathematical implementations and the binding test's
expected transition law. Exact source snapshots, regression failures and passes,
build logs, wheel/native hashes, observations' hashes and old/new benchmark
results are included. Native wheels remain on compute, outside the public bundle.

## What was wrong

**Capture from a fixed near-mouth volume.** During a filling step the mesh uses
a fixed, well-mixed near-mouth water volume `V_near` and mean capture flow `Q`.
The original dye inventory obeys `dM/dt = -Q M/V_near`. Its capture probability
over `dt` is therefore `1 - exp(-Q dt/V_near)`. The old clipped linear expression
`min(Q dt/V_near, 1)` was a first-order approximation: over one turnover in one
step, it captured every parcel instead of 63.212%. Refining the same turnover
into four steps gave an expected 68.359%, and into twenty steps 64.151%.
The corrected probability gives the continuous solution for all three divisions.
`exp_m1` retains accuracy for small exchanged fractions.

**A draining marsh is different.** Its volume shrinks, and a well-mixed pool
retains a constant concentration as water leaves. The exact retained inventory
is proportional to its remaining volume. Its existing exit probability
`(V_start - V_end)/V_start` is preserved, including complete release when empty.
Replacing this with a fixed-volume exponential would introduce another error.

**Bidirectional river dead zones.** The existing model specifies entry rate `a`
and exit rate `a/beta` (the model documented in `parcel.rs`, following the
van Mazijk dead-zone representation). For stored fraction `S`,

```text
dS/dt = a (1-S) - (a/beta) S
S_eq = beta/(1+beta)
S(t+dt) = S_eq + (S(t)-S_eq) exp[-a(1+1/beta) dt]
```

The old implementation sampled a single one-way exponential using the starting
state, omitting possible exits followed by re-entry within the step. The exact
two-state endpoint law now includes these returns. Each call still consumes one
uniform draw. A native regression at `beta=0.25`, `a=1e-5/s`, `dt=100,000s` gives
63.15% stored with the old implementation, compared with the 19.865% mass-balance
solution. The independently built repaired binding gives 19.58% in 40,000 draws,
within the predeclared 0.8 percentage-point sampling tolerance. The regression
also checks both starting states with one, four and twenty divisions.

This is an endpoint-state correction. The caller still assigns movement from
the final mobile/stored state rather than integrating the exact within-step
mobile time. Flow and near-mouth volume can also vary between steps. These
remaining approximations require trajectory/convergence tests separately.

## What actually changed against river observations

The unchanged published Rhine and Maryland benchmark scripts were executed with
separate old and repaired native bindings. Baseline `--check` exactly reproduced
the committed results. The repaired runs regenerated `results.json`; measured
curves, hydraulic data, coefficients, seeds and scoring procedures were unchanged.
Measured and no-storage rows are identical between variants.

| Existing benchmark | Before | Repaired | Interpretation |
|---|---:|---:|---|
| Waal shape RMSE, 1/day | 0.035 | 0.035 | Unchanged at published precision |
| Lek shape RMSE, 1/day | 0.049 | 0.048 | Small improvement |
| Waal centroid absolute error, days | 0.127 | 0.128 | Slightly worse |
| Lek centroid absolute error, days | 0.020 | 0.022 | Slightly worse |
| Maryland, retaining each old fitted beta | — | 4 better, 2 worse, 3 unchanged | Mean relative shape-RMSE change -0.001544 |
| Maryland, repeating its existing leave-one-release-out fitting | — | 5 better, 2 worse, 2 unchanged | Mean change -0.019311; includes refitting |

The larger refitted Maryland mean change is mostly Monocacy case 9, whose selected
storage ratio changes from zero to 0.1. It must not be presented as the direct
benefit of the transition-law fix with parameters held fixed. Every fold and both
comparisons are in `comparison.json`. Maryland's velocity is derived from dye
centroids, so these are shape checks, not independent travel-time validation.
These historical dates and random seeds have been used previously; this is not
a new holdout. Same seeds do not keep stochastic paths matched after transition
decisions change. Small curve differences alone establish no reliable forecast gain.

## Retained failures and resource limits

The first Rust test attempt had an ambiguous floating-point literal and failed
compilation. Its logs remain. After adding the type annotation, the unchanged
engine failed both new probability tests; the draining-store control passed.
All three tests pass with the repair, including their coarse/fine divisions.

The first river build attempt incorrectly reused the old native artifact across
two source trees sharing a Cargo target directory. Different wheel hashes alone
did not catch this: the enclosed native modules were byte-identical. Those
outputs are retained in [rejected-build-cache](rejected-build-cache/INVALID.md)
and are **not repaired-model results**. The accepted rebuild uses separate target
directories for each source, requires different native-module hashes, and checks
the diagnostic native transition probability before any benchmark is scored.

The valid bindings and four river runs used 65.329 CPU seconds and 476,000,256
bytes peak memory in a 2-CPU, 4-GiB, zero-swap service under `fdmr-research.slice`.
Focused regressions used a separate 1-CPU, 2-GiB ceiling. All numeric libraries
and Cargo builds used one thread/job; full receipts are in `resources.json`.

## Reproduction

Verify the published archive arithmetic without compute access:

```text
python tools/validation/particle_timestep_repair/storage/analyse.py
```

This verifies every archived byte, source differences, unchanged benchmark inputs,
successful variant-specific native behavior and all river comparisons. It writes
the derived `evidence/comparison.json`.

For a fresh native run, prepare separate `baseline2` and `fixed` directories from
the recorded main revision, containing the workspace manifests, `crates/`, both
river benchmark directories and `python/tests/test_parcel_binding.py`. Overlay
the corresponding archived `*-parcel.rs.txt`, `*-tidal_storage.rs.txt` and
`*-binding-test.py.txt` snapshots into their original paths. The provided runners
use `/home/fdmr/venv/bin/python` and `/home/fdmr/.cargo`; adjust those paths to the
equivalent isolated build environment if necessary.

```text
python run_storage_tests.py STUDY_ROOT baseline2
python run_storage_tests.py STUDY_ROOT fixed
python run_river_benchmarks.py STUDY_ROOT
```

The river runner refuses to overwrite its result directory. Full inputs, native wheels
and results are retained at
`/srv/fdmr-compute/research/particle-timestep-20261205j/storage-tests/`.

One separate approximation remains unmodified: network pools use a first-order
exit probability with the current pool volume. A change there needs explicit
transient-volume and within-step exit-time tests. This experiment also does not
resolve overlapping marsh capture regions, moving particles' exposure within a
step, shoreline reflection, or the long-horizon Richmond/Chipps paths.
