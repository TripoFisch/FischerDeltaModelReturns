# Particle timestep repair experiment

The [frozen declaration](plan.json) separates manufactured physical correctness,
numerical timestep sensitivity and field accuracy. It declares168 primary fresh
cases, plus at most8 component-attribution cases if both shoreline and storage
repairs are present. No velocity field, geometry or production timestep is tuned.

The baseline is main revision `2dc34bb2fc28093448d2b067b0e14636956432ee`.
Both sources use the same opt-in, read-only diagnostics in `tracer_flush`:
hourly two-dimensional mesh moments/quantiles and stored mass, plus fixed
first128 persistent parcel tags at selected snapshot hours. The scorer removes
only those optional fields before requiring exact legacy output equality for
fresh baseline60-second/storage-on cases. Tags are paired by identity, not by
their array position after a transfer. Missing/network tags remain unmatched.

Build three research copies using only internal `MAX_DT`60/30/15 changes, holding
Region exchange and Gate sampling at300 seconds:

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
mass gaps and unsupported transfers. Every failed0.5-percentage-point fraction
screen remains in the result, alongside full paired curves and spatial support.

All computations run under `fdmr-research-hour.slice`, at most4 CPU equivalents,
10GiB RAM and zero swap for this task, within the aggregate8CPU/22GiB research
envelope. Builds use one Cargo job and numerical libraries one thread. Never
reuse the previous shared target's executable: it was overwritten by a
15-second research build. This workflow retains each binary in its own frozen
build directory with source and executable hashes.

The input dates/sites are development evidence. Same random seed does not
couple stochastic paths across timesteps. Positive-diffusion comparisons use
three-seed distributions as well as individual results; those ranges are not
environmental confidence intervals. More dye outside the Gate does not by
itself establish improved physics or observed accuracy.
