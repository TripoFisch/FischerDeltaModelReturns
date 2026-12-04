# Continuous river-state field comparison

The continuous river benchmark preserves the state used by the existing
`RiverTracer`. It does **not** demonstrate a general improvement in river travel
prediction. With independently measured bridge velocities, final-site CDF scores
improve in only 3 of 9 cases and the mean slightly worsens. When velocity is
conditioned on observed travel, average shape scores improve, but individual wins
are sensitive to random seed and timestep.

## Matched experiment

The original [plan](persistent_plan.json) evaluates nine previously used Maryland
releases on Antietam Creek, the Monocacy River and Conococheague Creek. Both
implementations use the same sparse measured widths/depths, endpoint slopes,
lateral-mixing law, zero added storage, first-site concentration-curve samples,
4,000 parcels and common release timestamps rounded up onto the timestep clock.
No geometry, storage, bend or mixing coefficient was fitted or selected.

The segmented helper restarts transverse positions at observation-section
boundaries. The continuous benchmark runs the existing native river engine over
all elements in each station prefix, keeping transverse state between elements.
Separate prefix replays provide station arrival distributions. The release is
conditioned on the first observed station, rather than simulated from the
original injection site. Initial transverse positions are uniformly assumed,
not measured. Native and segmented engines also differ in RNG ordering, numeric
precision and integration when crossing elements. These are comparisons of whole
implementations, not an isolated intervention on lateral persistence.

The first downstream station has no internal section join and is a numerical
null control. Its nonzero differences demonstrate those additional effects. The
native-arrival arrays are sorted and are not paired parcel identities.

Every predicted parcel remains in the original mass denominator; no cloud is
renormalized into the observation window. The observed comparison curve is
normalized only over measured concentration support. Unobserved tails and field
mass recovery are not established by this comparison. The CDF Wasserstein score
below is a distribution discrepancy in hours; lower is better.

## All nine primary final-site results

Each entry is segmented -> continuous at 60 seconds, seed 20261204. The last
column is continuous predicted standard deviation divided by observed standard
deviation for the shape-only case; below one means a plume that is too narrow.

| Case | River | Measured-velocity CDF hours | Shape-only CDF hours | Shape-only spread ratio |
| --- | --- | ---: | ---: | ---: |
| 1 | Antietam Creek | 41.527 -> 41.567 | 3.135 -> 3.082 | 0.310 |
| 2 | Antietam Creek | 9.528 -> 9.566 | 0.358 -> 0.285 | 0.730 |
| 3 | Antietam Creek | 20.991 -> 21.041 | 1.103 -> 1.056 | 0.519 |
| 6 | Monocacy River | 5.203 -> 4.873 | 1.351 -> 1.113 | 0.788 |
| 8 | Monocacy River | 6.305 -> 6.460 | 0.766 -> 0.599 | 0.774 |
| 9 | Monocacy River | 54.197 -> 54.340 | 7.804 -> 7.592 | 0.489 |
| 10 | Conococheague Creek | 0.485 -> 0.435 | 0.535 -> 0.469 | 0.727 |
| 11 | Conococheague Creek | 10.766 -> 10.973 | 1.429 -> 1.311 | 0.653 |
| 12 | Conococheague Creek | 0.163 -> 0.121 | 0.179 -> 0.134 | 1.035 |

With measured velocities, mean CDF distance changes **16.574 -> 16.597 hours**,
with 3/9 improvements. Cases 1, 2 and 3 still put no predicted final-site arrivals
inside the observed sampling window. Case 9 arrives approximately **54.34 hours
early**. Keeping transverse state does not fix these geometry/travel-time errors.

With observed-centroid velocities, all nine primary final-site scores improve:
mean **1.851 -> 1.738 hours**, a 6.1% reduction; median individual improvement is
**4.4 minutes**. This variant already knows the observed segment travel times
and tests shape only. Eight of nine continuous final plumes remain too narrow,
with median spread ratio **0.727**. The measured-velocity median is **0.488**.
At the first-station null control, shape-only scores improve in only 3/9 cases
and their mean worsens **0.627 -> 0.645 hours**; the largest primary difference
there is about **6.9 minutes**. Small downstream gains cannot automatically be
credited to lateral persistence.

## Follow-up robustness, declared after the primary scores

The separate [robustness plan](persistent_robustness_plan.json) was declared at
2026-12-04T20:54:07Z after examining the original scores. It retains all nine
shape-only cases and unchanged physics, adding two seeds and selected 30-second
checks. Original plans/results were retained. These are bounded exploratory
Monte Carlo/timestep checks, not a new holdout or a significance test.

| Seed, timestep | Cases | Final-site improvements | Mean segmented -> continuous CDF hours |
| --- | ---: | ---: | ---: |
| 20261204, 60 s (original) | 9 | 9/9 | 1.85115 -> 1.73782 |
| 20261205, 60 s | 9 | 9/9 | 1.84216 -> 1.72119 |
| 20261206, 60 s | 9 | 7/9 | 1.83932 -> 1.72648 |

Cases **1 and 3** regress under seed 20261206. Seven of nine cases retain a
final-site improvement across all three 60-second seeds, but these repetitions
are not 27 independent field events.

The finer-step check is more cautionary. With seed 20261204 at 30 seconds:

| Case | Segmented -> continuous CDF hours | Outcome |
| --- | ---: | --- |
| 1 | 3.14772 -> 3.09730 | Improves |
| 9 | 7.66322 -> 7.77368 | Reverses to a regression |
| 12 | 0.17138 -> 0.12116 | Improves |

Case 9's original improvement was **0.21215 hours**; at 30 seconds it becomes a
**0.11045-hour regression**. The mean across these three finer-step cases also
slightly worsens, **3.66077 -> 3.66405 hours**. Changing timestep also changes RNG
consumption and the rounded release support, so this is not a pure truncation-
error estimate. Three seeds and three finer-step cases do not establish
statistical significance or convergence for the other events.

## Accounting, reproducibility and interpretation

All **258 score rows** (132 original plus 126 follow-up) contain all 4,000 parcel
arrivals, with no horizon censoring. All **129 native mass budgets** report zero
residual; the largest difference between accumulated released mass and one unit
is about **8.2e-14**, from floating-point accumulation. This verifies numerical
accounting in these conservative tests, not field dye recovery or complete
ambient water budgets. The two runs used about **96.38 CPU seconds** combined.

[persistent_summary.json](persistent_summary.json) preserves every metric in
all 258 rows, with named metric columns, native budget columns, primary tables,
all station/settings aggregates, plan/input/code/native-module/curve hashes and
archive hashes. Shared metric text is normalized into `metric_constants`; zip
`metric_columns` with each row's `metric_values` and add those constants to
recover its complete flattened metric record. Geometry is unchanged and remains
available in the hashed full result artifacts.

Raw results and curves remain on the compute server:

- `/srv/fdmr-compute/research/interface-river-20261204a/persistent-curves`
- `/srv/fdmr-compute/research/interface-river-20261204a/persistent-robustness`

The archive manifests are recorded in the summary: `spill-results.tar.gz`
(SHA256 `91074d3cc386c588274cc0f49ece3dc8b8a5c683c9f386fdca15e713d07fe00d`)
and `robustness-results.tar.gz`
(SHA256 `f3459062bef7b585e613f1f58d7233fd3ef513a078598d57ea45a4ae36175f75`).

Run with `persistent_curves.py NEW_OUTPUT --plan PLAN.json`, using either saved
plan and the matching native module. Existing output directories are rejected.
These results describe previously used historical Maryland data with sparse
section proxies. They establish neither Sacramento spill skill nor issued
forecast performance. The useful completed change is a benchmark that exercises
the engine's continuous state without artificial station resets. Before making
stronger physical improvement claims, isolate numerical/RNG effects and validate
whole plume shapes and timing on independent field events with better geometry
and storage constraints. No production coefficient or new physics was selected
from these results.
