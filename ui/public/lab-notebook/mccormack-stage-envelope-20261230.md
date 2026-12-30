# Can any plausible common water surface produce the shape of the observed marsh?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mccormack-stage-envelope-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Even choosing a single water level after seeing the February image cannot match the fixed shoreline on this grid. Choosing separate levels for small areas can beat it, but only by abandoning a common water surface.

## Question

Would giving every opening its own real local river level resolve the apparent flood-area error, or does the terrain itself put visible and hidden water in the wrong order?

## Method

Before estimating local stage, give three simpler explanations the strongest possible chance. Exhaust every distinct terrain level, static connected spill level and common adjustment of native depth. Compare optimal binary footprints with the installed map, a no-adjustment baseline and an oracle area matched by total visible fraction. Include no wet cells and all wet cells. Never split ties to improve the score. Report false positive and negative counts, volume, required level and disagreement.

On February 22, 2025, evaluate both full-scene optimistic bounds and transfer a fitted level across disjoint western and eastern halves. Recheck all nine SCL placements and repeat on cells with a same-date bare or open-water majority to limit vegetation effects. Do not combine the latter diagnostic with the whole-tract result.

Separately give the model a deliberately excessive number of free water surfaces. Partition the grid into 2 by 2 and 4 by 4 rectangles at fixed projected-grid spans. Fit each rectangle independently to the image. Compare their impossible best cases, attainable area and volume with the single-level oracle. A locally improved score is a diagnostic of spatial structure and must not set real water levels.

## Measured

Miss counts, transfer errors, level and volume implications, grouped spatial error floors and sensitivity to the image grid.

## Results

The fixed map missed 111 of 627 classifications. The best flat level missed 152, the connected spill level 138 and a common adjustment to all two-dimensional depths 152. Moving the optical data by one pixel never reversed the ranking against the map. Connected levels still had 17 to 39 more misses.

Matching the visible area as closely as the tied cell heights allowed filled 413 cells against 412 majority-water cells. It placed 106 wet cells outside the visible water and missed 105 inside with a flat surface. The connected calculation made 96 and 95 such errors.

Transferring the fitted level between east and west gave 243 misses for a flat level and 233 with connectivity. Excluding vegetation and mixed-majority cells changed the result. A connected level fit to all 572 remaining cells missed 95, better than the map's 111, but failed with 207 misses when transferring between halves.

Allowing four local flat levels still missed 151 cells. Up to sixteen independent levels reduced this to 83, and to 81 with connectivity. These levels were selected on the very footprint being scored. Their combined minimum compatible volumes were about 1.81 and 1.78 million m³. Replicates matched exactly.

## Physics

The terrain puts some apparently bare areas below others that show water. A single level adjustment cannot reverse this ordering. Spatially varying water levels, older terrain and errors in optical classification remain separate hypotheses.

## Prediction

This retrospective limit is deliberately optimistic. The comparison uses one scene and an isolated two-dimensional state. It does not evaluate the coupled tidal pool or a real forecast.

## Decision

Reject a common water-level offset as a way to fix map alignment. Audit the active tidal pool and its mapped support directly. Do not fit independent zones to a single picture.

## Limitations

Oracle levels look at the image they score. They bound what these simplified surface models could explain. Neither spatial partitions nor vegetation screening measure a true water level. The hydraulic model may support gradients beyond these families.

## Reproduction

With the mccormack-cover-20261230 study inputs, put tools/validation/mccormack_cover_20261230 on PYTHONPATH alongside the terrain and imagery helpers. Run python tools/validation/mccormack_stage_envelope_20261230/envelope.py ARCHIVE SUPPORT. Compare with bounds.json. For each class selection, index 4 is the unshifted image. Volumes are at the lowest level admitting the chosen cells.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Full and restricted results retained separately. The image was never used to change a model level.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mccormack-stage-envelope-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mccormack-stage-envelope-20261230.json)
