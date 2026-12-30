# Can mapped flood duration explain recurring water without seeing historical photos?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-hydroperiod-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Mapped wetland duration helped only after accounting for the width of excavated features. Treating every pixel touched by a narrow feature as entirely wet caused substantial errors.

## Question

Can wetland categories locate the missing footprint without using observed water frequency at each pixel?

## Method

Use the same fixed area and classify long-lived, seasonal and temporary potential water separately from unknown or managed classes. Repeat after removing excavated polygons.

## Measured

Report side-by-side disagreement, per-date errors, geographic controls and photos kept separate from historical evidence.

## Results

Ranking all touched wetland pixels by the tested duration order missed 16.38% of visible locations. Plain terrain missed 14.90%. Using only pixel centres lowered the rank error to 10.10%.

Excluding the excavation modifier from that priority reduced the touched-pixel error to 9.43%. It remained below raw ground and finer spill under the stricter screen at 10.83%, compared with 15.64% and 14.27%. The all-location historical approach still did better at 9.13%.

The excavation sensitivity helped the five 2006 dates, but hurt the lone 2011 case by eight pixels. Breaking historical frequency ties by the full duration labels worsened average error from 7.80% to 8.02%. Known-area controls reversed that direction, from 9.34% to 8.01%.

## Physics

Subpixel support matters. A duration class is insufficient to determine the width of a canal or a flooded field.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Do not elevate every touched pixel or exclude all excavations. Prioritize fractional water coverage and independent dry-season geometry.

## Limitations

The ordinal labels describe a hypothesis about frequency. They supply no measured depth, width or seasonal operation. Removing a modifier from priority does not imply those waterways should be erased.

A mixed 30 m pixel can contain water and dry levees. Raster support choice changes apparent area, particularly for thin features.

## Reproduction

Follow README.md in tools/validation/delta_flood_boundary_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered with local wetland type codes available, before testing ordinal water regimes.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,080 position, 216 flow and 36 bank checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-hydroperiod-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-hydroperiod-20261230.json)
