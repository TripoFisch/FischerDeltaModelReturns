# Full river spill curves: faithful continuity, unresolved reach volume

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-continuous-spill-curves.html) · River budgets and transport · 2026-12-04 · completed

The benchmark now exercises the existing continuous river engine without resetting transverse parcel state at observation sections. It preserves mass, but measured-velocity travel errors remain large. Conditional shape gains are small and sensitive to random seed and timestep.

## Question

Does retaining continuous parcel state improve the entire downstream dye curve, including travel, spread and censored mass?

## Method

Retrospective notebook write-up of the completed primary experiment and its separately declared post-result robustness follow-up.

Use nine previously examined Maryland releases from Antietam Creek, the Monocacy River and Conococheague Creek. These are reused field benchmarks, not new independent holdouts.

Compare the segmented resetting helper with continuous RiverTracer prefix replays using identical first-station release timestamps, sparse bridge geometry, mixing law, zero added storage and 4,000 parcels.

Run both independent bridge-velocity proxies and an explicitly shape-only variant whose velocity is supplied by observed dye-centroid travel.

Preserve the original released-mass denominator, including late or censored parcels. Use the first downstream station as a null control for numerical differences.

After the primary scores, keep all physical parameters fixed and test two extra seeds and selected 30-second runs. Do not treat these repetitions as new field events.

## Measured

Full-curve CDF distance, arrival quantiles, centroid, spread, peak and fraction arriving before, within or after the observed window.

Native released, retained and exited mass; censoring and field-tail limitations.

Seed and timestep robustness, including the no-internal-join null control.

## Results

The primary experiment produced 132 comparisons; the follow-up added 126. All 129 native budget records close with full conservative mass accounted.

With measured bridge velocities, final-site CDF distance improves in only 3 of 9 cases and its mean slightly worsens: 16.574 to 16.597 hours. Low-flow Monocacy arrives about 54.34 hours early.

With observed-centroid velocity, primary shape distance improves in all 9 cases, averaging 1.851 to 1.738 hours. This conditions on observed travel and therefore cannot demonstrate travel prediction.

Eight of nine conditional final plumes remain too narrow, with median predicted-to-observed spread ratio 0.727.

One added seed improves only 7 of 9 cases. At 30 seconds, the low-flow Monocacy conditional comparison reverses from an apparent improvement to 7.663 versus 7.774 hours, a regression.

First-station null differences show that RNG ordering and crossing integration also change; the comparison cannot isolate a causal effect of lateral-state persistence.

## Physics

Retaining state across sections makes the benchmark faithful to the existing engine and fixes an artificial interface assumption. It does not supply the missing reach-average active water volume or a measured transient-storage law.

## Prediction

No general spill travel improvement is demonstrated. The large measured-velocity errors and narrow plumes outweigh the modest conditional shape gains. Flood-wave timing results elsewhere cannot validate these particle travel curves.

## Decision

Keep continuous-state benchmarking and full-mass scores. Prioritize measured reach volume, independent particle travel and storage evidence before tuning bend or dead-zone coefficients.

## Limitations

Bridge sections are sparse proxies, not reach surveys. Uniform initial transverse position is assumed rather than measured.

Observed unit-area shapes are conditional on the sampled concentration window; unobserved tails and complete field recovery are not established.

The engine variants differ in RNG ordering and integration as well as section-state persistence.

These reused Maryland rivers do not validate Sacramento geometry or support transplanting their coefficients.

## Reproduction

Run persistent_curves.py with persistent_plan.json and preserve the original result before using persistent_robustness_plan.json.

The compact summary contains all 258 metric rows, 129 native budgets and source/archive hashes. The primary and robustness runs used 41.31 and 55.07 CPU seconds on the bounded compute server.

## Record history

- 2026-12-04 · Retrospective public write-up. The robustness plan was declared after primary results and is labeled as such; no untouched holdout or significance claim is added.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-continuous-spill-curves.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-continuous-spill-curves.json)
