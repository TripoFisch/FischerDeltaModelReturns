# Can exact projected overlap improve the flood observation calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-projection-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Exact geometric overlap modestly improved the nine-point camera comparison and conserved the projected area.

## Question

Will integrating the physical support of each mapped wet fine cell reproduce satellite coverage more accurately than nine point samples?

## Method

Use the same seven archival images, twelve hydraulic realizations, fixed dry controls, alternating target cells and shared camera coordinates. Assign wet area to its stored fine-cell owner and keep every hydraulic volume and transfer unchanged. Project each active angular cell into the 30 m camera plane using its four actual corners. Distribute by polygon intersection and verify the sum of all camera contributions against the projected input area for each cell. Reject unsupported clipping, overlap or empty grids. Report the difference between planar projected area and the area convention of the hydraulic ledger without adjusting flux. Compare the projected boundary against the previous single-owner sampler.

First test analytic square, rotated and partial cases, duplicate and nested overlap rejection, conservation under resolution change and translation, and an independent comparison against a direct clipping method on synthetic non-axis-aligned cases. Check sparse dimensions and maximum weights. Use double precision and bounded memory. A general observation component must have no site, seasonal or hydraulic parameters.

Apply the same full-area weights at every mapped level. Compare the original nine-point fraction, the earlier symmetric footprint, the single-owner sampler, and the new area fraction on identical target support. Keep fractional loss and both types of binary error in the full footprint, core, margin and far fringe. Require a conserved projected sum to within one ten-thousandth of a pixel and physically valid bounds. For a prediction improvement require both April dates to improve under both hydraulic rates without worse false or missed wet or any loss in May. Do not alter any benchmark or default.

## Measured

Report geometry tests, sparse footprint, per-step projected area residual, optical error, source-area conventions and every failed criterion.

## Results

The sparse map contains 620,861 nonzero weights linking 348,680 fine source cells to 133,200 camera locations. Eighty independent polygon clipping examples matched within 2.3 times ten to the minus sixteen in pixel fraction. Analytic, clipping, rotation, overlap and resolution tests passed.

The largest discrepancy between summed visible area before any score mask and projected input area was below 0.000000004 square metres. The projection differs from the solver planar area convention by as much as 94,762 square metres. No stored volume was changed.

Fixed-loss April errors fell from 959 to 951 and 1,350 to 1,349. Prior-loss errors fell from 4,849 to 4,837 and 1,665 to 1,651. Neither false nor missed water increased in these comparisons. The May result stayed at 32.

The earlier symmetric control still won some comparisons and the single-owner alternative sometimes tied. The test cannot support replacing the current score or observation rule.

## Physics

Projection conserves area in the camera plane independently of the solver cell-area convention. A score evaluated only on earlier land cells can omit genuine projected support near the edge.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain the reusable operator offline and test additional water flags. No changes to the forecast, scoring benchmark or production map.

## Limitations

Planar quadrilateral support treats the short projected edges as straight. Optical response is not a perfect square optical collector. The upper bound is geometric consistency rather than a new depth measurement.

Only a straight-edged projection of each fine quadrilateral is integrated exactly. Real camera blur and the historical ground surface remain uncertain.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:19:48.493525+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-projection-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-projection-20261230.json)
