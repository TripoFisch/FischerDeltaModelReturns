# Can broad and narrow sensors cooperate without forcing a sudden change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-borrow-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

One vote from the prior connected shoreline reduces the earlier graph error while missing less water than the older contact control.

## Question

Can a learned correction to the existing contact map keep the finer shoreline and avoid extrapolating a regime change between sparse high stages?

## Method

Keep each earlier year out of all optical fitting. Before opening any later view, compare a graph with one earlier coarse-map vote, three earlier coarse-map votes or one connected-terrain vote at the supplied stage. Each vote is the cost of one mislabeled date. Add this to the constrained wet and dry error counts before minimizing the four-face graph. Retain the coarse result outside fine support. Ensure fixed-prior cases are monotone with increasing measured level.

Compare a separate area-constrained alternative. Fit total wet fraction as a nondecreasing function of level on earlier QA labels from the independent Landsat study, then retain as many preceding 10 m graph corrections as possible subject to that budget on the stable reach. Clip the target to the range between the finer graph and the older prediction, changing only pixels on which they disagree. Use independent mapped distance as a ranking tie breaker and never split a tied class by array order. No new water volume may be assigned by this visibility procedure.

For a second physical comparison, keep the graph in the measured 100 m channel corridor and use connected elevation in the surrounding field when the measured stage exceeds the highest unpaired optical low-flow stage in other years. Compare the same spatial split without a physical switch. Keep earlier controls intact.

## Measured

Apply the preceding joint location, area and high-flow checks including false wet and missed water separately. Compare the coarse prior and simpler flow switch explicitly. A local improvement limited to one assay or area is descriptive. Do not tune a parameter after the later windows are opened.

## Results

The one-vote correction saved 841 errors, from 13,816 to 12,975 in the reach. The lower corridor improved from 415 to 397.

The false-wet rate in the reach rose from 5.10 to 5.21 percent while the missed-wet rate fell from 2.95 to 2.23 percent.

Three votes produced 13,814 reach errors. An area limit gave 13,712 and a channel-only correction gave 13,877. None cleared every support and accuracy requirement.

## Physics

The older optical test contributes information where fine imagery samples only one state. A shared-neighbor cost resists isolated visible specks. Neither estimates a new bed elevation.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Freeze the one-vote correction as the single primary transfer test. Retain both the existing contact control and all alternatives without promotion.

## Limitations

A coarse independently sensed water label may share the same atmospheric conditions. A stage-area mapping does not tell whether a water source was rainfall, a gate or the mapped channel. A visibility vote must not modify bed or transport.

The earlier vote and the fine observations can share season and water conditions. A change in visible area does not imply extra storage or a change in flow.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:13:42.829699+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-borrow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-borrow-20261230.json)
