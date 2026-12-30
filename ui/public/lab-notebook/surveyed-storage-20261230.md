# Can a small stage table preserve the storage of the surveyed bed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/surveyed-storage-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Centering jumps in surveyed area more than halved typical storage-table error across seven basins. Two sites nevertheless lost accuracy at their worst elevations.

## Question

The model compresses many ground elevations into a few points for its area table. Can a portable alternative preserve volume and tidal storage changes more closely without increasing the row budget?

## Method

Use equal-area bed samples as a mathematical reference, not direct measurements of current water. Freeze the full set of already available regional ground and bathymetry JSON sources with finite cells or soundings. Include only the stored geometry convention of each table. Separate ground cells from soundings. Retain dry starts and shallow bins.

Test the existing equal-share table and two distinct alternatives. Place the same rank boundaries around each representative level but center discrete steps between count changes, or construct a monotone table from secants of exact volume on successive level intervals. No sensor fitting or names in either method. Keep the lowest and highest bed, nonnegative increasing area, constant area above top, at most 49 rows and all serialized feet distinct.

Check absolute volume error, error in surface area and volume exchanged across small level swings over the bed range, both before rounding and after the actual feet and acre precision. Include shallow levels and report the worst site. Withhold the non-McCormack surveys from any redesign and score separate equal-site summaries. A candidate must reduce typical and worst volume error and typical storage-swing error without increasing worst surface error, changing active inputs, or violating area/precision constraints. Require a separate hydraulic regression before adopting a new rule.

## Measured

Row count, level spacing, area, volume and tidal exchange errors in physical units and as fractions of full footprint and capacity, after unit conversion.

## Results

We checked three ground grids and four bathymetric surveys. With the same 33 to 36 rows, centering each sampled jump cut the median volume error from 0.1460% to 0.0665% of capacity after exporting the table. The worst normalized error fell from 1.599% to 0.407%. The median error in water exchanged by a level swing fell from 0.1546% to 0.1153% of the swing times full area.

Average volume error fell on every survey. At McCormack-Williamson it fell from 9,120 to 3,110 m³. Leaving that tract out still reduced the median from 0.1234% to 0.1046%. These are differences against sums over stored terrain, not errors against a river gauge.

The largest absolute error at New Hope increased from 28,857 to 65,123 m³ and at Clifton Court from 12,127 to 18,697 m³. The worst normalized area error within the bathymetry group increased from 1.518% to 1.612%. The overall surface maximum across all seven still fell from 3.245% to 2.985%.

The alternative using interval-average area raised the median volume error to 0.2164%, and its worst error reached 5.925%. It particularly struggled at surveyed basins with deep channels. Independent reports matched byte for byte.

## Physics

A stage table connects a few water areas with straight lines. Counting every cell exactly at its bed on the upper side of a step biases some intervals high. Centering discrete jumps helps with that bias but can also misplace the edge of a broad shelf.

## Prediction

No hydraulic driver, issued forecast or initial condition changed. Some real survey rows are blended with different data above a transition level.

## Decision

Keep the existing tables. Centering passed the aggregate checks and warrants further study. Reject interval-average area as a general replacement. Test maximum-error controls before considering a hydraulic trial.

## Limitations

The integration reference is the stored bed, not observed volume. Soundings in some pools inform only part of a blended table. No improvement here independently establishes a forecast gain.

## Reproduction

Run python tools/validation/surveyed_storage_20261230/survey.py twice in the native project environment. Compare outputs with survey.json. The first 10% of the vertical range, 1,001 uniformly spaced levels and both sides of bed jumps are reported separately. Swings span 0.05, 0.25, 0.5 and 1 m.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · All seven surfaces reproduced. Local worst-case losses kept the centered candidate out of current model inputs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/surveyed-storage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/surveyed-storage-20261230.json)
