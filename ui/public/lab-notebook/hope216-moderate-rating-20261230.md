# How safely can an old rating classify the onset of broad flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-rating-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Learning a replacement rating from other winters did not improve the state discharge estimate.

## Question

Do departures between state and federal discharge reflect rating differences rather than gauge-height timing?

## Method

Use only the open 2017, 2019 and 2023 station and field pairings. Screen the same supported dates. Report phase-space differences at matching station levels within 3 cm, timing sensitivity and flip counts around 50, 100, 250 and 500 cubic metres per second. Separate federal instantaneous and measured section totals. Do not overwrite either archive or call a sensor defective.

Withhold each entire year. Compare independent monotone height-to-flow curves from the other two winters. Fit the logarithm of one plus approved instantaneous flow against matching station level. In a separate fitting arm use only direct section total flows from those winters. Hold end values outside support, report how often that is necessary and retain genuine zeros. Neither estimator receives target discharge. Keep the original computed state flow as a control.

Require lower normalized median absolute error across every evaluation year and no extra switches at the 100 cubic metre per second diagnostic cutoff in each year, including the strictly earlier-to-2023 test. Check rising and falling ambiguity by contemporaneous discharge differences on paired near-level observations. Keep directly observed level as the preferred driver when the discharge scale is too uncertain.

## Measured

All dates are development observations. Separate quality classes, high- and low-flow comparisons, unit tests for monotone responses, clocks, target labels withheld from fitting and prior-source digests.

## Results

On 49 matching times the state median relative discrepancy from the federal series was 7.07%. A rating learned from earlier or later other winters gave 25.20%. Direct sections alone gave 22.32%.

Three archive estimates and eight field estimates fell beyond the fitted support and were limited to its ends. The state record changed four decisions at 100 cubic metres per second. Each fitted approach changed three.

Neither replacement won across the required winters.

## Physics

Sorting the same heights differently cannot resolve a moving channel section or a changing stage-flow relation.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain both archive references. Do not install a replacement discharge curve.

## Limitations

Instantaneous federal flow can itself come from a rating. Direct field readings may include debris, noisy flow, different offsets or disagreement in time. A stage-based estimate is not an independent flow measurement.

An operator rating is not a direct independent measurement. Leave-winter-out fits can include observations after a target date.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:29:35.994906+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-rating-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-rating-20261230.json)
