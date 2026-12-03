# Model quality improvement program

The user authorized autonomous execution of the five-stage roadmap on 3 December 2026. The preceding assessment and experiment artifacts are in the chat workspace's `outputs/model-quality-review.md` and adjacent evidence folders. This specification preserves that scope across sessions.

## Outcomes

1. Correct rain missing-value ingestion and retry/backfill semantics, fetch configured measured virtual gauges, and remove the physically implausible Bay current correction at its cause. Missing inputs must remain identifiable as missing.
2. Run a permanent matched comparison against observations, raw source models and strong simple baselines. Preserve issue/version provenance, actual publication time, matched sample support, actual lead coverage and independent observation counts. Distinguish retrospective reconstruction from forecasts and uncertainty from a decorative certainty curve.
3. Improve river operations/geometry/travel time/storage where supported by evidence. Validate the full conservative spill arrival/mass-flux distribution at the river–Delta handoff, including first arrival, peak, tail and mass; do not invent a bend multiplier or enable uncalibrated Sacramento storage as truth.
4. Add issue-preserving coherent river/weather ensemble experiments and observation-based initial conditions for probabilistic 14-day outlooks. Score distributions and thresholds against genuine future outcomes; no claim of 14-day validation until outcomes exist.
5. Introduce additional rain/soil/satellite inputs through reproducible, latency-aware ablations. Prioritize radar precipitation and existing soil/snow data; retain observational limits and avoid double-counting basin rain already embedded in river forecasts.

## Constraints

Keep existing model/region interfaces and published fields compatible. Preserve recorded forecasts and model versions; never backfill future observations into old forecasts. Changes require behavior-focused regression tests, relevant scientific comparisons and review. Production data repairs must be scoped, backed up and auditable. Validation runs use isolated data/output folders. A passing software test does not justify physical-skill claims. Measured-data dependencies can limit scientific promotion even when the implementation is complete.

## Decisions

Work proceeds in independently reviewable increments on `codex/model-quality`, reusing the clean existing checkout from `origin/main`. The user explicitly requested autonomous execution, so routine design, test and implementation choices do not require another approval conversation. Preserve failures and negative experimental results. Any production promotion must carry a tested revision and rollback path.
