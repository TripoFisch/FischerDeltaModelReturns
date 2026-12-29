# How much area could the unsurveyed banks of Tom Paine hide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-banks-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The new surface survey could not supply reliable bank heights for the missing Tom Paine profiles. A possible water surface near the gauge had too little margin to settle the question.

## Question

Can independent land elevations bound the missing part of each submerged cross section?

## Method

Use DWR's hydroflattened land elevations outside the measured wetted sections. Bound the missing area against the archival section under horizontal and vertical uncertainty.

## Measured

Water-plane support, exposed banks and limits on missing area at the surveyed locations.

## Results

All 15 requested one-foot terrain windows passed projection, size and file checks. All four previously supported sections along 185 failed the level-water test on both axes. A three-line median gave the same failures.

At the separate gauge location the central and median slices found a possible plane at 3.008 and 3.007 ft. That already covers the 3 ft target on the central estimate. Under the alternative 5 ft outer-bank limit, area at 3 ft would lie between 223 and 242 ft². The archived 256 ft² is only 5.4% above this upper bound as a share of the archive, inside the 10% test.

At 5 ft the same gauge section spans 374 to 438 ft². The archived 404 ft² lies inside. Near the intake, two candidate planes were near 3.28 ft. They provide no direct evidence of depths or of the gate state.

## Physics

Failure to identify a level plane can result from vegetation, a narrow slough, edited surfaces or an oblique projection. A land-elevation raster alone cannot resolve the submerged channel.

## Prediction

Geometry support only. No new forecast or tide comparison.

## Decision

Withhold a broad change. Use independent bank limits without a plane assumption in a separately registered test and retain the measured low-stage discrepancy.

## Limitations

Terrestrial laser data do not see through water. The outer limits depend on monotone bank rise and comparable positions across survey years.

## Reproduction

Retrieve the DWR clips with tp_bank_sources.py and run tp_bank_coverage.py with the earlier 2021–22 submerged survey. In the stages dictionary, each pair identifies water level and outer bank height in feet NAVD88.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The plane check withheld the four profiles and retained a gauge-only upper limit.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-banks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-banks-20261229.json)
