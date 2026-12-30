# Can one paired satellite view initialize the same withdrawal law on every date?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-single-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

One prior picture with paired labels improves both fixed-rate error totals in a narrow case. It also increases false coverage.

## Question

Does using two optical interpretations of the single issue picture improve the next mapped water extent at every available start?

## Method

The paired-clear count interval improved the second fixed-rate case in the preceding experiment but did not cover the first. Build the equivalent interval from the current picture alone. Keep the independent 300 cubic feet per second removal scale unchanged throughout. On the earlier training tiles use the registered starting stage, QA alone, paired QA, paired LEDAPS and all possible label disagreements, with clear and two-pixel buffer masks. Use available metadata only from the issue date and prior controls. Do not fit loss or terrain to a later picture.

Test two distinct alternatives. Exclude impossible pixels from the count inversion where no physically reachable level gives a wet majority. Separately use location agreement instead of wet count, estimating the level that minimizes training mistakes at the cells where both products agree. Retain all physically admissible finite intervals and choose the widest optimal contiguous interval midpoint, breaking equal widths toward lower volume. Report any saturation instead of assigning an unbounded stage. Validate against exhaustive small examples, ties and impermeable footprints.

Measure error on the opposite half of the next picture. Reproduce the old reference and score all retained ground, even if some unreachable pixels had been excluded from estimation. Require both April tests to have fewer misclassifications, no increase in missed or excess water, consistent support across held halves and no loss on the last May picture or across alternative available labels. Include the complete range of predicted wet counts for the paired uncertainty case. No production change on one event.

## Measured

Record which improvement is robust to using only an issue picture, where unsupported area is important, and whether the conditional uncertainty interval covers later counts.

## Results

Using only buffered locations where both classifications agree reduced 6 April errors from 951 to 941 and 22 April errors from 1,349 to 1,257. False wet increased from 519 to 527 and from 684 to 860, respectively.

The unresolved paired-clear range included both later April counts. Its midpoint missed 955 and 1,243. Omitting physically unreachable pixels from estimation changed those totals to 959 and 1,241. The location-minimizing alternative had 1,085 and 1,417.

All 84 single-picture states had finite solutions. The May control retained 32 misses. None of the variants met the two-direction, optical and spatial checks.

## Physics

The starting shoreline affects excess water and missing water in opposite directions. A smaller combined count does not necessarily improve both.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Preserve the optional offline estimator and uncertainty range. Do not change the operational display or issue-state initialization.

## Limitations

A count interval treats disputed labels as unknown and all other labels as correct. The dynamic surface is still a single horizontal stage. This development test shares optical instruments and an earlier event with the experiments that suggested it.

These methods depend on a fixed loss taken from earlier engineering comparisons. The agreement screen cannot detect a shared camera error.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:48:38.926447+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-single-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-single-20261230.json)
