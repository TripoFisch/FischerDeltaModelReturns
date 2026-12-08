# Native midpoint adapter shutdown handoff

Branch: `research/gate-midpoint-native-20261206`, based on main f4b5909b.
Research feature: `hydraulic-midpoint`; it is not a default feature. Root owns
commit/push, CI, experiment launches and any later release decision. Do not
merge or deploy this unverified candidate. No remote numerical job was launched
by the adapter agent.

Implemented, awaiting the final coordinated build:

- `crates/fdmr-math/src/layered/midpoint_adapter.rs`: separate, transactional
  one-layer fixed-width pressure/continuity adapter, immutable reference M/A/D,
  fixed horizon-wide norm/error budget, actual midpoint boundary clocks,
  full-versus-two-half error control and gross accepted-half ledgers.
- `layered.rs`: feature declarations/state and an exact preaccepted-amount seam
  in the existing scalar transport kernel. Default None-path rate arithmetic is
  unchanged. Candidate donor admission occurs before transport; no cap or mass
  floor is accepted. State, hints, reports and outer Python saved slots survive
  a refusal unchanged. Explicit hydraulic resets/ordinary advances invalidate
  only the research configuration; passive dye setters do not.
- `saint_venant/section.rs`: read-only full-knot constant-width eligibility.
  Actual native array shapes are checked, so changing public Params.layers
  cannot relabel a previously multilayer block as one layer.
- `crates/fdmr-py/src/{lib.rs,midpoint_bindings.rs}` and Cargo feature forwarding:
  pure graph oracle wrapper, explicit configuration/advance/audit and research
  state initialization. No ordinary advance return shape changed.
- Twelve Rust adapter tests and thirteen Python test invocations cover exact
  amount/rate roundtrip, donor fan-out, homogeneous salt/constant dye, passive
  dye independence, midpoint clocks, refusals, clone/save/restore and nested
  finite-column rollback. The pure operator has eleven separate agent-owned tests.

## API

`configure_midpoint(reference_level_m, horizon_s, boundaries, *,
relative_tolerance=0.02, absolute_tolerance=1e-12, initial_step_s=0.5,
minimum_step_s=1e-10, max_trials=100_000, norm_reference_level_m=None,
solver_tolerance=1e-13, solver_iterations=512)`.

Boundaries retain existing tuple syntax: `('level', level, [], [uniform_S])`
or `('closed', 0.0, [], [])`. Kinds lock for the horizon. Flow/type changes,
multilayer/nonrectangular/dry states, minmod, nonzero closures/wind and changed
Params refuse. Homogeneous salt admission tolerance is 1e-10*max(1,S).

`set_midpoint_cell(cell, area_m2, salinity)` and
`set_midpoint_velocities(face_velocity_ms)` initialize before configuration.
`advance_midpoint_transport(dt,start,end,wind0,wind1,tracer_start,tracer_end)`
returns the existing four-part transport shape. `midpoint_config()` exposes
fixed coefficients/maps/norm/budget; `midpoint_audit()` is last-successful-call
metadata. `flows()` remains the last accepted discrete mean face rate, whereas
`velocities()` is endpoint momentum. `successful_linear_iterations` excludes
core refusals that do not return an iteration payload; attempted solve count
and configured maximum iterations bound their cost.

The separate `barotropic_midpoint_trial` takes keyword arrays storage_m2,
area_m2,distance_m,depth_m,edges,external_nodes,gravity,eta_m,velocity_ms,step_s,
boundary_head_m,source_m3s and optional solver_tolerance/solver_iterations.
Its output is the agreed named state/amount/work/residual dictionary. External
amount is gain by the external owner; face amount is positive from tail to head.

## Verification status and next commands

Source-a passed all 22 then-existing new math tests. The broad debug suite was
stopped during existing parcel tests after the old wedge test completed; it is
not a full-suite pass. The first Clippy attempt retained nine diagnostics;
the second passed library checks but stopped on one test literal separator.
Those narrow fixes and the array-shape regression are now in PRIMARY. All five
formatted copy-back files were SHA-checked before replacement; receipts are
`formatted-copyback*.json` beside this note. The final change is only
`100000` to `100_000` in the test and matching Python signature default.
Local Python compilation, Ruff F/E9 and `git diff --check` pass.

Root's managed build directory:
`/srv/fdmr-compute/research/gate-native-midpoint-20261206b`.
Only bounded systemd research units may compile/run there: aggregate 2 CPU,
6 GiB, no swap, one numerical thread, finite wall limit.

Required remaining native checks, from repository root:

```text
cargo fmt --all --check
cargo clippy -p fdmr-math -p fdmr-py --all-targets --features fdmr-math/hydraulic-midpoint,fdmr-py/hydraulic-midpoint -- -D warnings
cargo build --release -p fdmr-py --features hydraulic-midpoint
python -c "import fdmr_py; assert hasattr(fdmr_py,'barotropic_midpoint_trial')"
python -m pytest --import-mode=importlib python/tests/test_layered_midpoint.py -q -p no:cacheprovider
cargo test --release -p fdmr-math --features hydraulic-midpoint midpoint
```

Also require the untouched 7,795-record witness with the feature off/on,
existing layered/binding tests, and root's independently scored frozen research
cohort before any scientific result claim. Feature-off Python environments
explicitly skip this research module, so assert the feature before counting it.
The code controls pressure-state error only; scalar temporal accuracy and
nonlinear/multilayer/real-Gate accuracy remain separate, unproved questions.
