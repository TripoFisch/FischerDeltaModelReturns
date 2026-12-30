# Does McCormack-Williamson flood from the lowest ground up?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mccormack-flood-order-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Water reaching cells through the lowest connected route beat ordering cells by bed height alone. The seasonally matched image was far closer than either terrain estimate. Ground height alone misses where the tract holds water.

## Question

How much of the remaining difference can the surveyed bed and mapped tidal openings explain if the total wet area were known?

## Method

Use only the pinned eight Sentinel classifications in the marsh residual study. Start independently with all 627 nonempty USGS 3DEP cells in the existing McCormack-Williamson ground block. Compare with the 1,500 marker positions separately. Confirm projected cell centres, sizes, sample alignment, coverage and total areas. Use the full classified views without using subsequent dates to calibrate earlier labels.

For each independent date measure open water on all grid cells with a majority of pixel centres observable. Score the wet fraction and a majority binary label. Record both sides of the error for the fixed 1.46 m reference surface even though it is an initial condition, never a reconstruction of the observed stage. Compare three orderings. Fill in increasing bed elevation, then from the configured openings using minimum spill elevations along four-connected ground, then follow shortest channel-connected cost with local bed elevation as a tie breaker. Handle tied cells proportionally. Flag unreachable terrain and ambiguity in openings. No informal adjustment to levels, locations, parameters or source geometry.

Compare each ordering at identical observed total wet count, clearly marked as an oracle diagnostic. Add an independent chronology check with 2025 counts transferred by month to 2026, fallback to prior median where needed. Compare to a prior-year binary per-cell template and the existing fixed map. Count missing coverage, mixed pixels and ties, test a full-pixel displacement and retain all dates. Only support an ordering if improvement over bed alone survives all four forward months, neither direction deteriorates substantially and each spatial shift agrees. Otherwise isolate the dominant uncertainty or the real seasonally varying process for follow-up.

## Measured

Errors in square kilometres and cells, reachability, rank, false dry, false wet and fractions by image. Separate equal-count diagnostics from chronological transfer.

## Results

The eight opening locations matched the configured bank faces after applying the dated works to all 627 cells. The 1.46 m starting level covers 546 cells and reaches 545 through a connected path. All cells can ultimately connect. The eight image grids contained 15,711 pixel centres, 24 to 26 per terrain cell.

When given the observed wet count on each date, the bed ordering missed 1,626 cell classifications across all eight dates. The connected spill ordering missed 1,498 and shortest path missed 2,964. These are diagnostics using known totals.

Transferring the earlier wet count to the same calendar month in 2026 gave 800 bed errors and 741 connected errors in 2,429 usable comparisons, a 7.4% reduction. The connected ordering improved every month and all nine pixel offsets. It still missed the fixed shoreline with 259 errors and the previous image template with 149. The template gave 146 false water and three false dry calls.

Within the grid the same comparison improved from 1,989.5 to 1,885.5 errors at marker locations, with proportional scoring of ties. Of 1,500 archived positions 58 fell outside the survey cells and 25 more fell above the starting level using half-open pixel membership. Their coordinate convention needs separate investigation.

Cell-based and source-rectangle longitude scales led to the same primary conclusions. Both passes of the primary results matched. The full records show ties, mixed pixels, fractional errors and omitted labels.

## Physics

The lowest intervening sill limits access to a depression. Distance from an opening alone did particularly poorly. Elevation and connectivity cannot identify open water under vegetation or resolve every channel smaller than the terrain cells.

## Prediction

These are classified satellite observations, with a chronological check using images seen earlier in development. They cannot validate stage or 14-day forecasts.

## Decision

Keep connected spill ranking for research against the bed-only control. Do not replace the map or hydraulic solver. Check why the archived pool positions and source cell coordinates disagree.

## Limitations

Land cover, mixed pixels and viewing conditions limit apparent open water. A long-term starting level need not equal surveyed water stage on any image date. No new date, independent forecast validation or station record is implied.

## Reproduction

Run terrain.py for the provisional cell assignment. Put the bay_marsh_residual_water_20261230 study on PYTHONPATH and run order.py with the frozen imagery directory and the parent of the prepared atlas and season folders. Repeat with --face for the bank-midpoint projection. Compare the outputs to rank.json and face_midpoint.json. Multiply each cell count by 0.00998001 for equivalent square kilometres, never applying that conversion to point counts.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified all configured opening cells and crest matches and repeated both ground and sample comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mccormack-flood-order-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mccormack-flood-order-20261230.json)
