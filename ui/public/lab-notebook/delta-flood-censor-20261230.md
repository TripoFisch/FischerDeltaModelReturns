# Do wet and dry fields rule out the inferred slope?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-censor-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Adding fully wet and fully dry fields weakened the apparent slope. The estimated gradient still changed with the subset of fields and the allowance for uncertain water labels.

## Question

Does treating wet and dry fields as one-sided bounds prevent a misleading tilt from partially flooded land?

## Method

Assign each earlier measurement an interval of terrain heights allowing a ten percentage point fractional error, then minimize robust distance beyond these intervals. Continue to initialize by matching the earlier area after selecting tilt. Include a synthetic plane for direction checks.

## Measured

Compare the retained, declining and levelled surfaces against flat and reversed controls on both earlier supports. Use a twenty point allowance as a sensitivity.

## Results

Three manufactured planes including opposite slopes and a level case were recovered to within 0.002 m per kilometre using exact cell fractions.

With a ten percentage point allowance, retaining the fitted tilt at fixed withdrawal improved one half on 6 April from 3.28 to 3.12 percentage points but worsened the other from 3.67 to 5.53. Across all tests it passed eight of twelve checks.

With twenty points allowed the 22 April coverage errors fell from 4.16 to 3.57 and 6.12 to 5.79, but both halves were worse on 6 April. None of the slope or decay choices passed consistently. The two orientation studies closed 360 volume checks within 0.000001 m³.

## Physics

A completely dry field limits how high water can be. A fully wet field sets a minimum height. These inequalities constrain the tilt while avoiding a false exact water elevation at either extreme.

## Prediction

Historical diagnostic using earlier Landsat images and modern terrain. No forecast, independent production benchmark or competitor was scored.

## Decision

Reject an event-specific tilt. Test any future gradient against simultaneous water levels at separated locations.

## Limitations

The fractional intervals are scenarios rather than calibrated confidence intervals. Some cells contain mapped water excluded from land storage.

The method fits one slope across two dates and an equilibrium water surface. It cannot resolve sub-basins with distinct drainage systems.

## Reproduction

Use the offline steps in tools/validation/delta_flood_storage_20261230/README.md. The replay requires the previously checked New Hope image and terrain caches. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after a fit to partial cells alone produced strong eastward slopes and higher April errors. The alternative has yet to be evaluated.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-censor-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-censor-20261230.json)
