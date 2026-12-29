# Can we trade fewer false calls for more correctly located reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-rank-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

With the same 720 calls, ranking by the speed of the weaker layer raised correct detections from 318 to 339. All three inland instruments gained at 2 cm/s.

## Question

Does the extra skill survive a common allowance for warnings, including readings where the model is unsure which layer is moving inland?

## Method

Count the opposition calls in the joint forecast over all scheduled times without inspecting outcomes. For the interaction fit, rank its weakest layer speed in the direction of strongest opposition and retain exactly the earlier count per launch. Separately rank by paired probabilities from a prelaunch week of errors, and by expected excess speed in the weaker layer from these same paired paths. Break ties by earlier time, never issue a zero probability or zero excess. Report how missing profiles change the matched allowance.

## Measured

Require at least as many correct calls and no more false calls than joint at matched retained counts for every site and group at 2 cm/s, and retain the comparison at 1 and 4 cm/s. Require 80% complete profiles in the initial 21 days, final prelaunch week and whole target. Report station and month omissions. A different allowance is not directly comparable.

## Results

The comparison used 26 starts with sufficient prelaunch data. The weaker-layer ranking cut false calls from 402 to 381. CM24, CM31 and TOL gained 14, five and two correct detections respectively. Dropping any single month still left at least 13 additional hits.

Ranking by probability gave 358 hits and 362 false calls. Ranking by expected excess speed gave 356 and 364. Each of these rankings lost two hits at CM31.

At the higher 4 cm/s threshold the weaker-layer rule lost one at TOL. Requiring observed opposition to last for two adjacent readings left a gain of just five at 2 cm/s.

## Physics

A strong current in one layer cannot establish that two layers oppose each other. The slower layer can be the limiting observation.

## Prediction

The primary equal-count result is encouraging. Some gains disappear when the threshold or duration changes. The forecast budget also depends on a separate complete reference forecast.

## Decision

Retain the speed ranking for transfer checks. Require improvement away from these three stations before using it in a warning.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-rank-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-rank-20261229.json)
