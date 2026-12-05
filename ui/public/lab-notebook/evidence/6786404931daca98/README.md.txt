# Python pipeline audit — 5 December 2026

This is a bounded architecture and data-integrity audit, not a new model-skill
experiment or a claim that every line was reviewed. It follows the frozen radar
and particle studies. Their archived source and evidence were not modified.

## Coverage and changes

| Domain reviewed | Finding or disposition |
| --- | --- |
| Adapter HTTP policy, radar providers/caches, NOAA field ingestion | Radar now has provider identities, bounded response reads and explicit freshness/failure status, as tested in its own study. Other adapters still have distinct download implementations; no blanket deletion or timeout-policy rewrite was made. |
| ROMS grid staggering, rotation, vertical averaging and field conversion | Missing wet-face velocity was replaced by zero while its face still counted in the average. Missing wet-cell level was replaced by datum zero. Both now propagate unknown. Land faces retain their established exclusion rule. |
| DSM2 quality and junction publication; own transport; Bay quality checks; experiment scoring | Native PSS-78 conversion maps NaN to zero under its legacy contract. A new shared `fdmr_plugins.salinity.from_conductance` boundary wrapper converts finite EC only and preserves all nonfinite input as NaN. Missing QUAL times and ordinary junctions no longer appear as freshwater. The finite native calculation is unchanged. |
| Published day assembly, station sampling and ledger consumers | Exact samples immediately before NaN gaps were lost through `0 * NaN`. They now remain available; interpolation through a gap still stays missing. Different day time steps, misaligned starts and changed column counts are rejected before assembly. Selected station columns are copied early instead of retaining every day's full grid. |
| Forecast extension, observation store, ledger/ensemble support | The store retains current revisions, not all historical versions. Availability snapshots and matched support remain necessary. Existing source/lead and ensemble-coherence distinctions were preserved. |
| Reach drivers, plugin/method registry and forecast-adapter discovery | These are configuration and dynamic-import entry points. Apparent lack of static callers is not evidence of dead code. No plugin was removed or live default changed. Registry check descriptions are not automatic claims that observational validation passed; documentation changes are owned by the release coordinator. |
| Publication lifecycle, cycle locks, compute job interface and main-only deployment guards | Existing content hashes, main ancestry checks, staging and atomic viewer activation were retained. Notebook downloads and smoke checks now read at most a declared limit plus one byte: 8,000,000 per asset and 16,000,000 for the manifest. Oversize responses fail before activation. |

## Measured results

The synthetic field-reader benchmark represents 12 days, 144 times per day,
16,000 grid columns and two fields, selecting three station columns. Its stub
returns Python lists like the native decoder. Each version ran in a fresh Linux
process with one numerical thread, under `fdmr-research-hour.slice`, one CPU,
2 GiB memory and no swap. Parent limits were checked as eight CPU equivalents
and 22 GiB; no new capacity was claimed.

| Metric | Before | After |
| --- | ---: | ---: |
| Peak process RSS | 824,852 KiB | 248,792 KiB |
| Approximate MiB | 805.5 | 243.0 |
| Single-run elapsed time | 1.452 s | 1.413 s |

Peak RSS fell **69.8%**. Both output hashes match and all values match an
independent analytic array exactly. Timing is one unreplicated run and does not
establish a speed improvement. This measures assembly after synthetic decoding,
not FDF disk I/O, a full live cycle or forecast skill.

Thirty-two manufactured ROMS combinations (two transforms, four angles,
land-mask/no-land cases, full/capped depth) produce exactly identical outputs,
including NaN masks, for finite wet inputs before and after the repair.
Missing-input cases have separate regression tests. This does not explain the
observed coastal mismatch: the preceding coastal input audit found no missing
native fields in its 106 archived files.

The bounded compute regression run passed **186 tests in 1.36 seconds**, using
the real installed native salinity function. It includes missing EC in channels,
unassigned junctions, missing pool EC and experiment scoring; finite-input exact
parity; field sampling; ROMS; radar/cache; store; ledger; forecasts/ensembles;
and Linux deployment-lock checks. This native binary was used only for existing
conversion/publication APIs, not as proof of a new solver build. Its SHA is in
`evidence/native.json`. The initial remote command named a nonexistent test;
zero tests ran, its log is retained as `tests-m2.log`, and the corrected suite
is `tests-m3.log`. Local Windows collection of native-dependent experiment tests
also stopped because that environment has no `fdmr_py`; native checks were
therefore run on compute. Changed code passes Ruff F/E9.

## Current defaults checked

- Bay–Delta `versions.default = "dsm2"`, Delta `flows = "external"`.
  The own-solver version is selectable, with a 21-day shadow window and its own
  transport warmed on HYDRO before transfer to the expanded solver grid.
- Salinity assimilation `use = false`. Initialization and assimilation research
  is not silently enabled by retaining its implementation.
- Rivers still use gauge-constrained travel-adjusted interpolation in
  `river_routing.model.build`; the downstream gauge is shifted forward in time.
  This is not the experimental causal routing or managed-storage water budget.
- Virtual runoff takes measured gauges when present, then the NWM storm part,
  then ARC-II curve-number runoff and a triangular hydrograph. Missing rain
  becomes zero with missing-hour metadata. GEFS's live virtual-gauge switch is
  false. Soil/drainage/operation experiments are not the live default.
- Bay currents come from SFBOFS with regional corrections; coast currents from
  WCOFS with a 100 m carried-depth cap, source-supported ownership and the
  existing section-discharge correction. These are not a coupled new 3D solver.

## Remaining risks and maintenance boundaries

1. ROMS depth and layer means renormalize to finite vertical support. A partial
   column may therefore look like a complete mean. Changing that policy needs
   full consumer and coverage analysis; this audit does not make that change.
2. Previously cached transformed coastal fields may already contain fabricated
   zeros and cannot reveal their original missing mask. The repair applies when
   raw fields are converted again. No historical caches or published records
   were silently rewritten or invalidated here.
3. Non-radar adapters still have unbounded aggregate/download paths; socket
   timeouts are not hard total-transfer deadlines. Provider-specific byte and
   deadline limits need measured response-size coverage before broad adoption.
4. `runner/update.sh` installs native/Python code before all later viewer steps
   finish. Main-only identity is enforced, but a later failed build does not
   roll back the complete installed model environment. Atomic whole-environment
   releases require a separate deployment design.
5. Notebook edge publication has no independent cross-process deployment lock.
   Its official workflow must remain serialized; atomic symlink replacement
   alone is not a multi-writer transaction.
6. The observation store overwrites revisions. It cannot reconstruct arbitrary
   historical as-issued inputs without the retained issuance snapshots. Neither
   a successful replay nor repository presence establishes predictive skill.

The shared salinity wrapper deliberately leaves native PSS-78's legacy clamp
contract unchanged. Tests verify that contract and the publication boundary's
mask. The current `bay.py` changed after the radar study only to use this wrapper;
the radar study's archived sources remain exact, and `hfradar.py` retains its
scientifically verified SHA recorded in `evidence/receipt.json`.

## Reproduction

Evidence files and baseline source are small and listed by SHA-256 in
`evidence/manifest.json`; each is well below the public 8,000,000-byte item cap.
The baseline is commit `c5dd86ac3bc10a12fb922833eab9e1398884eeaa`.

On Linux with NumPy, run each benchmark command in a fresh process:

```sh
python tools/validation/python_pipeline_audit/bench_fields.py tools/validation/python_pipeline_audit/baseline/cycle_fields.py
python tools/validation/python_pipeline_audit/bench_fields.py python/fdmr_runner/cycle_fields.py
```

With the repository's Python dependencies (including SciPy), finite ROMS parity
needs neither network access nor native compute:

```sh
PYTHONPATH=python python tools/validation/python_pipeline_audit/check_roms_parity.py tools/validation/python_pipeline_audit/baseline/roms
```

Native mask regressions require the real `fdmr_py` package:

```sh
PYTHONPATH=python python -m pytest python/tests/test_salinity_masks.py python/tests/test_dsm2_fields.py python/tests/test_cycle_fields_contract.py python/tests/test_main_deployment.py python/tests/test_roms.py
```

The full executed suite, resource limits, source hashes and raw logs are recorded
in `evidence/receipt.json` and adjacent files. The staged complete test-source
archive remains on compute by the hash in that receipt; it is not required to
read the raw results or rerun the individual published checks from this commit.
