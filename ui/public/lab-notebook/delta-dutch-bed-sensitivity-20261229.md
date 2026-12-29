# How much does the unknown creek bed matter to the storage estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-bed-sensitivity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

One extra metre below the strictly visible low-water mask adds very little water, because the mask itself is very small.

## Question

Surveyed land levels and visible creek openings alone do not give the channel depth.

## Method

Compare the conditional surface-based lower bound with 0.5 m and 1 m more water in the median persistent low-water mask only. Check changes in total volume and in exchanged tidal prism separately, retaining the actual date-dependent stage range. Report a lower-bound deficit rather than fitting bathymetry to error.

## Measured

This is a diagnostic only. No deployment or validation claim from a surface survey. Keep acquisition dates, datum, alignment and uncertainty explicit. Preserve known stations and flow controls.

## Results

On the west footprint the joint optical and low-water screen finds only 168 m². The 0.5 and 1 m scenarios add 84 and 168 m³ to the minimum inventory, against a mean minimum of about 78,988 m³.

When the same submerged patch is wet throughout a tide its constant added volume cancels from the measured range of the storage curve.

## Physics

A constant unseen depth can change the age and amount of salt in resident water even if it leaves the geometric tidal prism unchanged.

## Prediction

The strict footprint is too limited to bound true channel storage from above.

## Decision

Do not adjust marsh bathymetry from these small numbers. Preserve both as lower-bound sensitivity cases.

## Limitations

Visibility is a stringent filter in this vegetation. No observed depth or salinity profile is available to validate unseen water.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-bed-sensitivity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-bed-sensitivity-20261229.json)
