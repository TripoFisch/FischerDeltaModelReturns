# Run the Dutch side inlet as a two-dimensional Sturgeon test

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-grid-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The native water grid barely distinguished the lowest and highest inlet sills. At lower water the laboratory diverted 24.03% and 2.40%, while the main simulation sent 22.88% and 21.50%.

## Question

Can the flooded block separate a low entrance from a high dam and recover the effect of overtopping?

## Method

Compare a crest-preserving mesh, ordinary center elevations and ideal sill heights. Check stillness, mirror symmetry and a finer grid. Track water crossing the sill and dam.

## Measured

Side-channel fraction at x = 12 m, balance, hydraulic regime, approach level and hydraulic sensitivity.

## Results

The main grid recovered only 6.4% of the measured difference between the low and high flat sills. Its mean absolute error across eight conditions was 6.76 percentage points. Earlier directional entry calculations missed by 4.93 points.

Sampling the bed at cell centers appeared closer at 6.31 points, but let water cross the divider at low stage. Using design heights gave 6.68 points. No setup passed the screening rules.

Both still-water controls and transverse reflections passed. Refinement changed three branch shares by −0.51, +0.002 and +2.01 points. The last change exceeded the one-point limit.

The explicit update gave 3.26% and 3.08% in the two low-water controls. Its high-water B2 run did not settle. This large difference needs numerical tests before further transfer.

## Physics

Mass balance closed, but the simulated division of that water is sensitive to both the boundary treatment and the step formulation. The provisional tail level and a fixed ideal bed also differ from the evolving flume.

## Prediction

This was a laboratory flow test, with no Bay forecast change. Choosing the arithmetic update by its closeness to one sill would be misleading.

## Decision

Reject these grid setups as predictors of the physical intake split. Skip the conditional fine ensemble. Investigate why the paired numerical schemes disagree.

## Limitations

Measured outcomes are known. Representative approach depths substitute for missing tail stages. The mobile bed is held fixed and the elevations are approximate.

## Reproduction

Use the unmodified 2.1.3 native binding. Run sill_grid.py B1,B2 sample mirror and sill_grid.py A1,A2,B1,B2,C1,C2,D1,D2 reference center design. Run sill_grid.py A1,D1,B2 explicit, then sill_grid_score.py coarse. Only the base control required further testing. Run sill_grid.py A1,D1,B2 fine and sill_grid_score.py refine.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Recorded all failed variants, retained the unsettled B2 and refined only the eligible controls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-grid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-sill-grid-20261229.json)
