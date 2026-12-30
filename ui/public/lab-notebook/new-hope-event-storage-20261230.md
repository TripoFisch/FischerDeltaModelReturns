# Can a survey-based storage curve reproduce an intermediate flood outline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-storage-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A survey-based volume curve missed 103 of 2,776 water classifications on 6 April. Holding the earlier outline missed 521. This test uses a later image too.

## Question

Can an image-constrained net volume change between two dates explain an intermediate water footprint better than holding water fixed or changing level linearly?

## Method

Use the fully visible March 21 and April 22 outlines to invert volume on both the coarse terrain and the 3DEP subgrid. Estimate occupied volume on intermediate April 6 by linear volume interpolation, by linear elevation interpolation and by holding the starting level. Use both coarse beds and fine cell hypsometry. Independently extrapolate each candidate to the May 8 and May 24 dry tails and backward to March 14, enforcing nonnegative storage. Keep any late failures. Include a no-water control. All dates have been seen. This is a retrospective mechanistic test.

## Measured

Score wrong cell counts and wet intersection over union on each previously accepted date, matched masks, fixed 1 km checkerboard and both water thresholds. Verify volume inversion conserves computed storage at the test stage. Compare to the same-day spatial test and quantify the inferred energy-independent net storage change. No extrapolation claim if any date regresses.

## Results

With both end dates fit on one half of the tiles and the interior date checked on the other half, interpolating volume gave 103 errors on the finer terrain against 136 with coarse beds. Linear level on the finer terrain gave 228. Holding the March image gave 521. The finer volume method matched 94.4 percent of the combined wet footprint.

At the stricter 90 percent water threshold the respective errors were 180, 248, 355 and 515. The primary finer volume calculation passed the volume inversion check in both halves.

Backward extrapolation to 14 March missed 137 cells against 58 holding the March image. In May the volume extrapolation reached zero and missed 14 and 11 small wet patches respectively. On 24 May the finer level extrapolation had only eight errors.

## Physics

Volume change and level change give different shorelines where the area of submerged land changes with depth.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Retain the volume and area curve for further local tests. Reject constant net loss as a general extrapolator. No model change or scorecard promotion.

## Limitations

This reconstruction uses images on both sides of the test date and dates seen in earlier analyses. No branch of the test predicts the operating decisions that removed water.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Run storage.py after the terrain and image checks. Compare all four test dates and both classifications. Verify exact inversion on the repeated-height control.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-storage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-storage-20261230.json)
