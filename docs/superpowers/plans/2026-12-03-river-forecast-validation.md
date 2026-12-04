# River Forecast Validation Implementation Plan

> **For agentic workers:** Use superpowers:subagent-driven-development or superpowers:executing-plans, with independent review before integration.

**Goal:** Establish independent operations skill, test own-water initialization and implement defensible improvements toward fourteen-day probabilistic support.

**Architecture:** Three independently testable workstreams share immutable source snapshots and explicit forecast origins. Experimental routing and initialization remain opt-in; confirmed defects receive regressions.

**Tech Stack:** Python, NumPy, SQLite, existing Rust bindings and Debian runner.

**Spec:** `docs/design/river-forecast-validation.md`

## Global Constraints

- No post-origin or scored downstream observation may enter its own forecast.
- Flow-wave timing and solute travel time are separate quantities.
- Experiment reads use immutable SQLite snapshots, never long transactions on the live store.
- Preserve production defaults until measured comparisons support a change.
- A partial day14 must remain partial in every score and claim.

## Review Focus

- Channel geometry fitted after an event must not be silently used in an as-of forecast.
- Missing lateral flows or withdrawals must not become measured zeros or a claimed closed real-world budget.
- Saved flooded-cell arrays must remain isolated after either transport branch advances.
- Verification and initialization stations/observations must stay separate through grid remapping.
- Provider member count, identity and native support must survive annual changes and missing forcing.

### Task 1: Independent operations benchmark

**Files:** `tools/validation/river_operations/fetch_observations.py`, `run.py`, `README.md`; `python/fdmr_plugins/river_routing/causal.py`; `python/tests/test_river_operations.py`.

**Interfaces:** An isolated observation store and raw-source manifest; `causal.delayed(times, values, targets, lag_s, max_gap_s)` returns supported interpolated flow or NaN, without terminal holds. `causal.route(components, targets, max_gap_s)` sums explicitly delayed independent contributions and returns missing support as missing. Runner records exact selected gauges, geometry cutoff, pre-event baseline and forcing support.

- [ ] Test immutable raw cache/source hashes, bounded timestamps and pre-event geometry selection.
- [ ] Fetch April1–25 local-day observations and independent tributaries/operations; preserve qualifications and missing coverage.
- [ ] Test constant-flow and pulse delay, complete pulse volume preservation, fractional timing convergence, no future input influence, and rejection of negative delays/nonfinite inputs. Gaps and unsupported tails stay missing.
- [ ] Implement causal lag routing with separate measured geometry and explicit independent tributary contributions. Do not conflate its delay-line water accounting with geometric storage or add a kinematic solver outside its physical applicability.
- [ ] Compare current reconstruction, upstream-only routing and simple release/persistence baselines on identical withheld targets. Report timing, magnitude, volume and unresolved lateral budgets separately.
- [ ] Run real pulse and timestep/grid sensitivity; document results and limits, then independent review.

### Task 2: Own-water assimilation

**Files:** `python/fdmr_plugins/transport/assimilate.py`, `python/fdmr_plugins/dsm2/shadow_transport.py`, `tools/validation/assimilation/forecast_origin.py`, related transport/assimilation tests and README/results.

**Interfaces:** Extract `shadow_transport.prepare(...)` from existing `solve(...)`, retaining its current inputs and defaults. Prepared state contains own-water grid, State, sources, initial transport, warmup/transfer checks and stations. Existing `solve` consumes that state unchanged. Experiment `run(..., hydraulics='dsm2', solver_days=21)` selects DSM2 or expanded own-water backend.

- [ ] Reproduce snapshot aliasing with bank exchange; require original and saved basin arrays/mass to remain independent.
- [ ] Fix deep copies of basin volume/concentration, test branched restart equivalence.
- [ ] Factor reusable production preparation and test preserved default sampling/transfer behavior.
- [ ] Add own-water paired experiment with identical initial state, origin cutoff and withheld stations; test analysis-increment mass accounting and future-observation invariance.
- [ ] Run November19 origin on archived own hydraulics, recording hashes, budgets, coverage and eight held-out station scores through the actual332-hour horizon. Test additional origins where independent archived inputs exist.
- [ ] Document whether gains justify promotion; independent review before integration.

### Task 3: Defensible fourteen-day support

**Files:** `python/fdmr_adapters/cnrfc_hefs.py`, `python/fdmr_runner/ensemble.py`, `tools/validation/hefs_sacramento/run.py`, tests and source/provenance documentation.

**Interfaces:** Existing `Series(issue, available_at, members, values)` and `matched_scores` remain the scoring contract. Add explicit native support/member-identity/forcing-readiness metadata. A routing extension may consume Task1 only after its independent test results are known.

- [ ] Verify group and point product horizons, provider member-count/year documentation and accessible meteorological forcing.
- [ ] Test dynamic member-count consistency, unambiguous positional identity and missing/short weather or river support; reject fabricated fourteen-day completeness.
- [ ] Implement the supported archive/identity/readiness corrections. Select and document a physically defensible extension or provider alternative from evidence before adding it.
- [ ] Run matched actual-outcome scores for every implemented alternative, including day14 coverage, CRPS, interval coverage/width and threshold Brier scores.
- [ ] Record exact unresolved external prerequisites if full joint forcing cannot be obtained; independent review.

### Task 4: Integration and delivery

- [ ] Run focused tests then full non-live Python suite, affected Rust checks and generated-document/interface checks.
- [ ] Independently review the full change and reproduce critical numeric results.
- [ ] Land reviewed changes with CI; deploy only confirmed fixes and validated default changes with backups and fresh publication checks. Retain unsupported experiments as opt-in.
