# At what resolution does the physical connection survive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-throat-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The western creek is sensitive to grid position even after the original resolution is doubled.

## Question

The 20 m mesh is narrower than most channels, but wider than this marsh throat at low tide.

## Method

Repeat the grid registration, area and tidal prism checks at 10 m, 6 m and 4 m. Compare port width with a throat lower bound from the eroded 2 m surface. Test an inlet offset of one grid width, an alternative four-neighbor threshold, and full connectivity without automatic water or levee cuts. No salinity selection.

## Measured

Evaluate only geometry and continuity, on exactly the dated DWR survey and masks before interpreting station errors. Do not add a fine connected surface atop the coarse one. Horizontal uncertainty exceeds a pixel and unobserved beds remain unknown. Retain baseline if no supported width.

## Results

Combined area and storage discrepancies using median beds are 0.136 at 10 m, 0.103 at 6 m and 0.104 at 4 m. A shifted grid gives 0.138, 0.124 and 0.104 respectively.

At 10 m, 7,301 cells survive the original terrain screen. The lowest-quartile elevation rule scores about 0.199 on this spacing. It does not improve the median result.

## Physics

A half-cell phase can change which high ground falls in the same cell as a narrow feeder. The score stops improving monotonically.

## Prediction

Grid fit is a geometry diagnostic, separate from salt or water-level skill.

## Decision

Test the 10 m scenario as a computationally feasible alternative. Do not claim convergence of velocities in the constriction.

## Limitations

No 4 m full hydrodynamic run was used to choose the opening. Exact bed elevations below the flattened surface remain unknown.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-throat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-throat-20261229.json)
