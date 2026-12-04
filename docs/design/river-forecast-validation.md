# River operations and own-solver forecast validation

The user authorized autonomous continuation on 3 December 2026: first validate
Shasta/Keswick-to-Delta operations and travel times, then test initialization on
our expanded solver, and close the gaps toward probabilistic fourteen-day forecasts.

## Decisions

Use the existing Python/Rust engine and isolated runner experiments. Preserve
production defaults until measured comparisons support a change. Reuse the clean
checkout on `codex/river-forecast-validation`; no additional worktree is needed.
The autonomous instruction covers routine design, implementation and review decisions.

The April 8–14, 2026 release pulse is an operations hindcast, with measured
Keswick flow and downstream observations withheld from routing. Compare release
timing, peak, recession and volume against current routing and strong simple
baselines. Flow-wave timing and solute travel time are separate quantities.
Fit geometry only on measurements before the event. Report tributary/diversion
coverage and do not call a reach with unknown lateral flows a closed water budget.

Current routing blends advanced downstream gauge records. Retain that as an
explicit reconstruction comparator, not independent predictive skill. Test an
upstream-only lag-routing experiment with geometry separate from discharge
forcing. Compare the existing wave-speed law with independent empirical timing;
preserve complete pulse volumes and distinguish delayed water from geometric
channel storage. Do not promote a new kinematic-wave solver: USACE limits that
approximation to steep channels without backwater, and the measured Freeport
area-discharge relation is nearly flat at low flow. That fit cannot supply a
credible downstream wave celerity. No fitted bend multiplier or unsupported
floodplain storage is added.

Own-water assimilation must use production expansion, operated boundaries and
flooded-cell exchange. Fix the reproduced basin snapshot aliasing before branching.
Free and initialized forecasts start from the identical saved state; only pre-origin
observations enter the analysis. Retain held-out stations, common scored samples,
state/input hashes, analysis salt increments and complete transport budgets.

The existing lower Sacramento HEFS export stops at hour264. Fourteen-day support
must come from real provider data or an explicitly tested physical extension,
never a held terminal value. Resolve provider member-identity documentation conflicts;
preserve positional member identity without inventing meteorological linkage.
Joint weather/river scenarios need a defensible common forcing relationship.
If an external source is unavailable, expose the exact missing prerequisite in
machine-readable readiness and results rather than asserting a complete forecast.

## Acceptance

Reproducible archived experiments, behavior-focused regression tests, independent
review and source provenance. No post-origin or scored downstream observation may
enter its own forecast. Numerical conservation is necessary but does not establish
observed skill. A partial day14 must remain partial in every score and claim.
Experiment reads use immutable SQLite snapshots, never long transactions on the live store.
