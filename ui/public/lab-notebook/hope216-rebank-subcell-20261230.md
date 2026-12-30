# Does retaining terrain support save the shoreline idea?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-subcell-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Forbidding movement into dry cells eliminated one physical conflict without producing a consistent gain.

## Question

Can a ranking restricted to mixed wet and dry pixels improve the earlier 1986 result without drawing water on fully dry soil?

## Method

Use the same seven authorized Landsat scenes, 12 historical mapped volume trajectories and two earlier observation geometries. Preserve every mapped cell at or below zero or at or above full cover. On issue-visible, normally dry areas, restrict changes to previously wet patches and cells strictly between zero and full. Preserve area separately for each four-neighbor connected subset of these mixed cells. Keep missing issue data unchanged. Test distance from the nearest issue-dry cell in each direction and prioritize the largest mapped wet share, its reverse, and the tied-unit mean.

Report earlier comparisons for both optical supports, rate assumptions, core and margin, with and without the two weakest delivery combinations. Keep all formal gates on all dates. Require both error types no worse, strictly better accuracy and fractional error on both April dates, unchanged or improved May and no systematic margin harm. Zero area movement across disconnected pieces and exact bounds are mandatory. No adjustment to operational rendering, hydrology or legacy evidence.

## Measured

Verify connectivity with separated and single mixed cells, area under ties and input reversal, excluded cells and exact earlier results. Report the number of active patches and amount of redistributed area.

## Results

The inward order made 1,069 and 1,474 errors under fixed loss. Filling the largest mapped fractions first made 984 and 1,354. The existing results were 959 and 1,350.

The inward order saved 37 mistakes against the prior-loss reference on 6 April but worsened squared error and lost 78 on 22 April. Leaving out the two highest-error date and rate combinations does not recover the fixed-loss comparison.

All fully dry and fully wet cells were unchanged. The largest absolute difference in mixed-area totals per connected unit was less than 0.00000000011 square metres.

## Physics

Connected mixed cells can share area without crossing dry ground. Their local elevations still have more useful information than an ordering based on the previous visible edge alone.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the original terrain placement. Test camera alignment independently from the distribution of water.

## Limitations

This tests a visible footprint under fixed hydraulic input. It cannot authorize giving an unresolved cell a new hydraulic volume. The transfer uses known event dates.

The half-pixel average can identify mixed cover in more cells than the nine-point rule. The two operators are reported separately.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:17:07.488601+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-subcell-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-subcell-20261230.json)
