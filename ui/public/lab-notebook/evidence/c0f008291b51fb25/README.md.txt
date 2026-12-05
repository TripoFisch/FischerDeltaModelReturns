# Richmond short-window trajectory diagnosis

The shoreline and storage repairs did not remove the long Richmond point-path
timestep sensitivity. This separately declared follow-up restarts the repaired
solver from **identical states** at 48, 72 and 120 hours and follows each for six
hours. It distinguishes fresh integration differences from differences that
have accumulated since the original release.

**Refinement is not uniformly monotonic.** The 30-second solution is farther
from the 7.5-second numerical reference than the 60-second solution in the first
two windows. The finer reference is not truth, and these results do not establish
asymptotic convergence or observed accuracy.

| Restart after original release | Six-hour endpoint error at 60 s | At 30 s | At 15 s | Gain of four initial 1 cm perturbations |
| --- | ---: | ---: | ---: | ---: |
| 48 h | 0.108 m | 0.220 m | 0.012 m | 2.66–14.89 |
| 72 h | 0.800 m | 0.830 m | 0.049 m | 1.74–3.01 |
| 120 h | 3.190 m | 1.154 m | 0.535 m | 4.29–16.41 |

All 24 accepted runs conserve their unit mass across all 144 hourly ledgers,
with no loss, unsupported transfer or handoff. The native initial position and
time are verified for every run. The three 15-second, one-parcel restarts
exactly reproduce **all 18 hourly coordinates** of the original 4,096-parcel
point cohort. The prior cohort had equal minimum and maximum coordinates, so
repeating identical parcels does not provide independent trajectory samples.

The short-window discrepancies are metres or less, whereas the original
14-day paths separate by kilometres. The centimetre perturbations independently
demonstrate stretching along these windows. Together this supports accumulated
integration error and sensitivity of the supplied velocity field as the next
focus. It does not prove a unique mechanism, exclude unresolved interpolation
or boundary errors, or justify calling the growth a Lyapunov exponent.

## Method and provenance

The [original amendment](amendment.json) was recorded before the restart runs.
At each restart, four unperturbed runs use 60/30/15/7.5-second internal steps;
four more apply +/−1 cm in x or y at 7.5 seconds. Storage, spatial diffusion
and network dispersion are off. Exchange remains at 300 seconds. Source field
bytes and geometry remain unchanged. Four fresh isolated Cargo targets and
compile-time identities bind every executable to its exact source manifest.

Only the research copies override `MAX_DT`. The identical diagnostic harness
records initial native coordinates without RNG draws or state mutation. A
strict coordinate gate found that decimal JSON parsing shifted the 120-hour
restart x by one ULP (2.3283e−10 m). The [coordinate amendment](coordinate-amendment.json)
preserves the incomplete attempt and uses explicit IEEE754 bits as strings
for diagnostic release coordinates and coordinate records. Geometry parsing,
production JSON handling and the solver remain unchanged. No tolerance was
relaxed.

Two earlier attempts are retained: a zero-case permissions failure while
reading a root-owned retained input, and an incomplete decimal-coordinate
attempt with 16 completed cases and a seventeenth rejected at its initial-state
gate. The accepted 24 cases are a separate supplementary diagnostic, counted
apart from the primary 168 cases, eight component cases and six integrity runs.

The accepted run used **47.73 seconds wall / 47.029 CPU seconds / approximately
276 MiB peak memory**, under one CPU equivalent, 2 GiB maximum RAM, zero swap
and one build/numerical thread in `fdmr-research-hour.slice`. Scoring used
0.277 CPU seconds and about 41.7 MiB. No production timestep was selected.

## Evidence and public reproduction

- `evidence/results.json`: all hourly vectors, reference differences, local
  order estimates, containing-cell identifiers and signed perturbation growth.
- `evidence/summary.json`: compact measurements and verdict for the notebook.
- `evidence/hourly-path-diagnostic.json`: read-only localization on the original
  long trajectories. Hourly depths stay above 9.18 m; these samples do not rule
  out every between-sample event.
- `evidence/raw-records-01.tar.gz` and `evidence/raw-records-02.tar.gz`: accepted specifications, initial-state logs,
  full hourly ledgers, manifests, source identities and both retained failures.
- `evidence/native-sources.tar.gz`: exact four accepted native sources and the
  superseded decimal-restart source. Binaries and full forcing remain on compute.
- `evidence/raw-manifest.json`: SHA-256 identity of all 451 files in the archives.

With Python 3.12+ and NumPy, reproduce the public arithmetic from a fresh directory:

```text
python tools/validation/particle_timestep_repair/trajectory_diagnostic/reproduce.py NEW_DIRECTORY
```

This verifies archive bytes, all raw records, the four compiled source identities,
24 native initial states, all 144 ledgers, 18 exact continuation checks and every
published score. It does not need a native binary or full forcing data. Running
the native experiments again uses `run.py RESEARCH_ROOT NEW_RUN_DIRECTORY` and
requires the separately hashed source fields retained on compute.

The original raw archive exceeded the notebook's 8,000,000-byte asset limit.
It was split into two archives without changing any of the 451 member bytes,
native-source archive bytes, or scientific results. The reproducer verifies
the complete member set without omissions or duplicates, as well as the size
of each archive. No model rerun or relaxed publication limit was needed.
To repeat this packaging operation from existing public evidence, use
`package.py EVIDENCE NEW_EVIDENCE --from-public`.

The next numerical work should examine local spatial/temporal interpolation and
triangle-crossing error, then evaluate convergence of positive-diffusion ensemble
distributions. These three reused development windows establish neither a
forecast-skill gain nor a reliable 14-day individual trajectory.
