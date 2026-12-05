# Particle timestep repair experiment

The [frozen declaration](plan.json) separates manufactured physical correctness,
numerical timestep sensitivity and field accuracy. It declares 168 primary fresh
cases, plus at most 8 component-attribution cases if both shoreline and storage
repairs are present. No velocity field, geometry or production timestep is tuned.

The baseline is main revision `2dc34bb2fc28093448d2b067b0e14636956432ee`.
Both sources use the same opt-in, read-only diagnostics in `tracer_flush`:
hourly two-dimensional mesh moments/quantiles and stored mass, plus fixed
first 128 persistent parcel tags at selected snapshot hours. The scorer removes
only those optional fields before requiring exact legacy output equality for
fresh baseline 60-second/storage-on cases. Tags are paired by identity, not by
their array position after a transfer. Missing/network tags remain unmatched.

Build three research copies using only internal `MAX_DT` 60/30/15 changes, holding
Region exchange and Gate sampling at 300 seconds:

```text
python run.py build --source FROZEN_SOURCE --out NEW_BUILDS --cache RESEARCH_CACHE --branch baseline
python run.py prepare --prior PRIOR_I_ROOT --builds NEW_BUILDS --out NEW_SPECS --cohort isolation
python run.py execute --specs NEW_SPECS --out NEW_RUNS --workers 4
python score.py --cohort NEW_SPECS NEW_RUNS --prior PRIOR_I_ROOT --out NEW_SCORES
```

Repeat preparation/execution for `dye` and `refinement`; use a separately
reviewed immutable repair source and `--branch repair`. Combine all complete
cohorts by repeating `--cohort SPECS RUNS` when scoring. Optional component
sources use `--branch shoreline_only` or `storage_only`, and the fixed
`attribution` cohort. The runner rejects changed specs, fields or binaries;
the scorer rejects partial cohorts, duplicate cases, missing hourly support,
mass gaps and unsupported transfers. Every failed 0.5-percentage-point fraction
screen remains in the result, alongside full paired curves and spatial support.

All computations run under `fdmr-research-hour.slice`, at most 4 CPU equivalents,
10 GiB RAM and zero swap for this task, within the aggregate 8 CPU/22 GiB research
envelope. Builds use one Cargo job and numerical libraries one thread. Never
reuse the previous shared target's executable: it was overwritten by a
15-second research build. This workflow retains each binary in its own frozen
build directory with source and executable hashes.

The [build-integrity amendment](integrity-amendment.json) follows a stale native
build discovered in a separate benchmark. Every subsequent branch and timestep
uses a fresh distinct Cargo target, and `--identity` must report the compiled
timestep and exact source-manifest hash. Six extra baseline integrity repeats
must reproduce all 2,016 hourly rows, including optional diagnostics, before
candidate interpretation. These are build checks, not additional independent
scientific cases. The original runner/harness and all completed outputs remain
archived separately.

`package_public.py ROOT NEW_EVIDENCE` archives every raw run and execution/source
receipt. It stores one common specification template plus per-case overrides,
and verifies that every full specification reconstructs to its original byte
hash. `reproduce_public.py EVIDENCE --work NEW_DIRECTORY` then recomputes all
published fraction, storage, spatial and timestep comparisons from public logs
without a native executable or the retained forcing archive. Native reruns
still require those separately hashed forcing inputs.

The compact `curves.json.gz` retains every case/hour and all fraction and
handoff curves. Full two-dimensional positions and per-unit storage arrays
remain in the complete raw replay archives instead of being duplicated in that
file. An initial oversized duplicate was rejected by the packaging tool's
15 MB check; its failed log and source are retained. The notebook's existing
8,000,000-byte limit then required repartitioning the raw archives into ten
smaller parts. `repartition.json` records that all 700 payload files and the
results hash stayed identical. The packaging tool now enforces the notebook
limit, and public reproduction was rerun against the new manifest.

The input dates/sites are development evidence. Same random seed does not
couple stochastic paths across timesteps. Positive-diffusion comparisons use
three-seed distributions as well as individual results; those ranges are not
environmental confidence intervals. More dye outside the Gate does not by
itself establish improved physics or observed accuracy.
