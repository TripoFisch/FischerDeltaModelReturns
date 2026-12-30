# Do the same ground pixels require a change in April net withdrawal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-shared-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

On exactly the same ground in all three pictures, the inferred direction of the April change depends on the water label.

## Question

Can any constant interval-mean net loss reconcile the three image counts on identical ground from 21 March through 22 April?

## Method

Use only 21 March, 6 April and 22 April 1986 in the prior broad image study and the two fixed earlier dry controls. Pair the existing QA and LEDAPS labels on exactly the same clear footprints at all three dates. Test their individual counts, all combinations of disagreements, and a buffer of two pixels against invalid pixels. Keep the alternating spatial halves separate as well as jointly. Do not use an inferred target volume as a prediction.

Project the mapped volume through the exact fine-area camera calculation. A pixel is wet only when strictly more than half of its area is wet. Convert observed wet-count limits to attainable volume intervals. Solve for decreasing volumes, minimum and maximum change of mean loss, constant loss feasibility and whether the fixed 300 cubic foot per second comparison can match all three dates. Include the shared middle state only once. Check actual discrete counts at feasible witnesses. Measure the minimum per-image extra wet or dry count tolerance to permit one constant rate and report that fraction of valid pixels.

Repeat with one-quarter and three-quarter occupancy thresholds as sensor sensitivities. Include synthetic cases with tied activations, unsupported area, dry limits, exact linear loss, genuine acceleration and an inconsistent trajectory. Treat the sign as robust only if both spatial halves agree and all optical methods that yield a solution agree.

## Measured

Report feasibility, sign and range of the inferred flow change across dates on a fixed support, avoiding a confusion between change in area and change in water volume.

## Results

The 31,679 jointly clear pixels give +0.039 to +0.048 m³/s from QA and −0.028 to −0.026 m³/s from LEDAPS. Allowing six or seven additional count differences per picture would admit a constant net loss.

With disputed pixels left unresolved, a pooled constant rate between 8.58 and 9.01 m³/s is compatible. On opposite spatial halves the respective intervals are 8.73–9.15 and 8.40–8.89. Shared rates alone need not imply shared starting volumes.

All 54 screen, threshold and spatial tests were retained. Strict activation, dry limits and tied levels were checked. An independent linear program confirmed all 144 synthetic extremum tests.

## Physics

Only the common middle volume enters both interval changes. Matching the physical support removes a source of artificial rate change, while camera classification still changes the sign.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Do not add a timed switch in April. Require a single volume per date across the two halves and test shoreline motion on the survey curve.

## Limitations

Counts do not validate individual locations. A pixel can remain incorrectly classified on all dates. Equal totals and common support do not recover unknown inflows or operating conditions.

QA and LEDAPS share a sensor and can agree on an incorrect label. Count compatibility can coexist with substantial spatial error.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:45:48.230658+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-shared-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-shared-20261230.json)
