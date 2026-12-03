# Model Quality Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Execute the authorized five-stage improvement program with reproducible evidence and honest forecast claims.

**Architecture:** Repair adapters and coupling before using their outputs to judge new physics. Extend the existing forecast ledger with a separate strict matched contest, then use that infrastructure for transport and ensemble/data ablations. Keep experimental configurations explicit until independent validation supports promotion.

**Tech Stack:** Python 3.11+, NumPy/SciPy/h5py, SQLite, Rust math/parcel engines, existing TOML region configuration and runner scheduling.

**Spec:** `docs/design/quality-program.md`.

## Global constraints

- No future-observation leakage into issue-time forecasts or baselines.
- Preserve existing published model/region interfaces and immutable forecast history.
- Regression tests must reproduce actual failure modes before implementation.
- Scientific validation uses isolated outputs, matched support and appropriate units/depth/datum.
- No uncalibrated bend/storage coefficient or unsupported skill claim.

## Review focus

- Invalid historical rain followed by a valid later day must remain repairable; missing is not dry.
- Virtual gauge fetches must deduplicate normal gauges and retain source/parameter correctness.
- Bay correction must keep crossing conservation without inducing unrealistic interior advection or silently returning a failed correction.
- Forecast comparisons must exclude predictions/observations already known at actual publication and report absent comparator coverage rather than fabricate ranks.
- New ensemble/data experiments must retain issue/member identities, initial-state provenance, latency and mass at reach handoffs.

## Task 1 — Rain and measured virtual gauges

Files: `python/fdmr_adapters/nws_precip.py`, `python/fdmr_runner/fetch.py`, `virtual.py`, `soil.py`, relevant Python tests and adapter/runner documentation.

Interfaces: preserve `NwsPrecipAdapter.fetch(areas,start,end)` and stored SI units. Configured `virtual_gauges.toml` measured series must enter fetch planning exactly once. Add a bounded repair tool only if existing fetch semantics cannot safely repair poisoned rows.

- [ ] Reproduce negative sentinel parsing, skipped historical holes, missing-day forecast suppression and omitted configured measured gauges with failing tests.
- [ ] Reject invalid/nonfinite precipitation, preserve real zero, allow exact-date retry/backfill, and protect downstream consumers of legacy invalid rows.
- [ ] Fetch configured measured virtual gauges through normal adapter dispatch without duplication.
- [ ] Verify targeted tests, then a real archived precipitation file and Dry Creek observations in scratch storage.
- [ ] Review, document and commit the independently usable correction.

## Task 2 — Bay correction

Files: `python/fdmr_plugins/fvcom/correct.py`, `flux.py` and related mesh/join code as diagnosis requires; `python/fdmr_runner/bay.py`; relevant Python tests.

Interfaces: preserve `match_crossings` output and crossing-flow accounting. Add diagnostic provenance where useful. Scientific evidence: node1873 on the 20261203T1815Z.r2 publication has raw speed0.151m/s but corrected24.865m/s on26Nov08UTC; compiled parcels experience19–23m/s. Audit artifacts are `outputs/quality-bay-seam-experiment.md` and `experiments-comparisons/bay_seam.py`.

- [ ] Reconstruct original geometry/crossing targets and identify the causal mapping/orientation/flow-path problem before changing the algorithm.
- [ ] Write a minimal regression reflecting that cause and a crossing-budget assertion.
- [ ] Implement the physical correction; do not substitute a velocity cap that silently breaks mass continuity.
- [ ] Rerun affected real fields and particle exposure, plus existing seam and mesh tests.
- [ ] Review, document and commit.

## Task 3 — Permanent matched contest

Files: new `python/fdmr_runner/contest.py`, `python/tests/test_contest.py`, `python/fdmr_runner/nightly.py`, ledger recording integration if required, documentation. Keep scoring implementation separate from legacy summary to preserve compatibility.

Interfaces: `contest.build(ledger_path, store_path, now, window_days=30) -> dict` and a CLI writing JSON. Groups identify station, quantity, model kind/code and lead; report actual lead extrema, cycle/observation counts, same-pair model/source/persistence RMSE/MAE/bias and explicit no-comparison status. Add a causal tidal harmonic plus recent-residual baseline where sufficient history exists. Nightly writes `validation/contest.json`.

- [ ] Test unequal missing support, changing versions, delayed publication, observation match cutoff, absent sources, exact issue matching, and genuine lead coverage.
- [ ] Implement strict retrospective and prospective grouping; compare variants only at equal issue/target/station definitions.
- [ ] Integrate bounded nightly generation with visible diagnostics and documentation.
- [ ] Reproduce prior audit results from a scratch ledger/store snapshot and review numerical scoring independently.
- [ ] Review and commit.

## Tasks 4–6 — Evidence-led transport, ensemble and data increments

These depend on the repaired inputs and contest interfaces. Before each implementation, record a concrete file/interface/test addendum after inspecting the existing module, then execute it without a user checkpoint.

- [ ] Task4: turn the river pulse audit into a durable actual-engine passage/mass-budget benchmark; implement evidence-supported release/operations/storage/geometry improvements; score at the Delta handoff with source/geometry held out where possible.
- [ ] Task5: preserve and read coherent archived river/weather ensemble members; execute reproducible paired free/assimilated experiments with proper probabilistic and threshold scores. Do not label scenarios calibrated forecasts before validation.
- [ ] Task6: implement quality-aware high-resolution rain and soil/satellite ablation inputs with realistic latency and coherent boundary accounting; retain useful/neutral/harmful results.

## Integration and delivery

- [ ] Run relevant Python/Rust/UI checks and scientific regression runs; obtain independent whole-branch review.
- [ ] Record each completed increment and remaining observation-dependent promotion gate in the progress ledger.
- [ ] Prepare reviewable commits/PRs, scoped data-repair evidence and tested runner rollout/rollback artifacts.

## Task 4 addendum: run the actual river engine and preserve its outgoing hydrograph

Inspection: the browser's `RiverTracer` already exports timestamped parcel mass, but Python exposes only simplified constant-reach helpers. The prior Sacramento experiment reimplemented the equations on frozen fields. Add a thin validated `RiverParcels` binding, plus a reusable published-field replay that reads changing daily hydraulics and writes arrival quantiles, an hourly mass-flux hydrograph, censored mass and conservation residuals. Validate known uniform-flow arrival and a changing-flow case before running the complete Sacramento reach. Keep hypothetical storage and bend coefficients out of production; use the benchmark to test sourced geometry, operating schedules and tracer calibration subsequently. Compare multiple seeds and time resolutions, retain publication hashes and source assumptions. Files: `crates/fdmr-py/src/lib.rs`, `python/tests/test_river_parcels.py`, `tools/validation/river_hydrograph/`. This is a conservative-solute boundary benchmark, not a claim that withdrawals, reactions, or poorly known storage are solved.

Task4 routing correction: a reproduced gap at the start of a forecast was filled with its final future value. Reset the chronological hold to the latest measurement before traversing forecast hours; regression requires [100,100,200,300,300], where the previous code produced [100,300,200,300,300].

## Task5 assimilation addendum

Run the existing transport analysis at the actual origin of the archived Nov19 forecast, with one shared free state and identical forecast forcing, and score held-out stations through day14. Preserve analysis mass increments, no later observations in initialization and no supplied station in the holdout. Add an explicit observation timestamp cutoff before grid rounding in `assimilation.for_run`, with regression: a reading one second after issue must not round back into the analysis. Historical observation receipt/revision limitations remain explicit. Keep analysis disabled in production unless the forecast-conditioned test supports promotion; the prior known-flow diagnostic alone does not suffice.

## Task 5 flow ensemble addendum

The CNRFC hourly HEFS files have one site/type header per column and 44
historical trace columns in documented 1980–2023 order. The Upper Sacramento
2026111912 issue reaches +720 h and its Lower Sacramento counterpart reaches
+264 h. The Sacramento experiment evaluates observed flow through +336 h
where the source reaches it and ends coherent mainstem routing within the
shorter archive's support.

- Add `fdmr_adapters/cnrfc_hefs.py` with `parse(data, group, issue, points)`,
  `fetch(archive, group, issue, points)` and `load(directory, points)`. Keep
  original ZIP bytes and a content hash, source URL, nominal issue, last
  modified and fetch receipt. Validate a product's filename, UTC targets,
  QINE column count, member identity and source units. Treat missing values
  as gaps. Test a changed download at the same issue, an identical repeat,
  truncated rosters, missing members and independent group horizons.
- Add `fdmr_runner/ensemble.py` with matched empirical CRPS, central interval
  coverage and width, Brier scores and per-lead/member coverage. Compare
  forecasts with pre-origin observed persistence and align separate
  distributions using the same observation and timestamp. Test exact CRPS,
  interval and threshold outcomes, expiry, publication lag, distinct
  observations and inconsistent issue/member sets.
- Add `tools/validation/hefs_sacramento/` to archive and replay the source
  issue. Run the existing river model once per coherent trace label through
  the contiguous common horizon. Pair free and observation-anchored boundary
  runs using the same traces, geometry and pre-origin measurements. Hold
  the Keswick release using an observed value through the nominal issue.
  Archive experimental member trajectories, forcing and geometry provenance
  and matched score coverage. The flow-only experiment holds the weather
  condition fixed. Any coupled river/weather scenario requires documented
  provider member linkage. HEFS trace years cannot be joined by ordinal to
  GEFS weather.
- Verify the original archives and score support independently with the
  runner venv in scratch. Record nominal and historical source availability
  separately from the local archive retrieval receipt. Report the limits of
  one reconstructed hydrologic event and observation revisions.

## Review-driven contest hardening

Independent review found ledger insertion precedes successful publication, disjoint default/variant recording cadence, held NOAA fields beyond their native horizon and lost observation conversion identity. Add successful activation receipts bound to a unique build token; legacy publication times remain unverified. Retain an immutable default counterpart when an alternate is retained. Track native source horizon and remove extended/interpolated held values from raw-source scoring. Migrate point uniqueness to include the conversion relation, preserving existing IDs and forecasts while giving new calibrations separate IDs. Regressions cover failed/retried publication, late activation, native-horizon crossing and two actual recorder calls with different conversions. Existing source archives cannot acquire missing historical receipt or calibration evidence retroactively.
