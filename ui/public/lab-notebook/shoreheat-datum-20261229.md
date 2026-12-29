# Do wetting thresholds change support around the thermometers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-datum-20261229.html) · Water temperature from tidal creek to coastal inlet · 2026-12-29 · completed

Changing the depth convention and idealized tide did not bring either slough point into the modeled ocean-connected water.

## Question

How much does the choice of depth field change which side of the modeled bank the instrument appears to occupy?

## Method

As part of the map check, inspect both available depths at each node. Compare the mesh hydraulic depth with native source-node depth if available and keep these separate. Use projected positions in UTM zone 10. Interpolate depth linearly within each triangle. Require at least 0.1 m of water and an ocean-connected graph of neighboring nodes with depth at least 0.1 m. Check topology independently of the station records.

Compute the zero-level geometry, plus 16 evenly spaced phases of a spatially flat 1 m amplitude tide as an explicit sensitivity. Keep exact mean-level distance to the nearest connected wet triangle or clipped section thereof and projected coordinates. Keep separate occupancy fractions and average positive depths for each resolution around each site. Compare with mapped water in the same projected footprints. Do not use measured temperature to select a depth.

## Measured

Mark any station on land under that geometry as unsupported. Report the spread of mean depths on supported phases and whether the two depth conventions change support. Require overlap rather than relying on nearest assignment.

## Results

For 16 idealized tidal phases on every grid, both slough points lacked connected support. Both pier points were wet in every phase.

At San Francisco, hydraulic depth changed from 5.58 to 4.54 m across resolutions. At Alameda it changed from 6.66 to 8.06 m.

The original San Francisco source-node depth interpolated to 4.25 m, compared with the original hydraulic value of 5.58 m. No depth was selected by minimizing a thermometer miss.

## Physics

A missing triangle cannot be restored solely by adding a vertical water level. The depth fields also differ from a measured mixed-layer depth.

## Prediction

The static sensitivity identifies a representation gap. It does not measure tide or temperature forecast skill.

## Decision

Investigate the branch geography independently of the thermometer time series.

## Limitations

The spatially uniform tide is a geometric probe. The source convention, reference surface, storage and any intervening berm all limit the meaning of the point calculation.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Investigate the branch geography independently of the thermometer time series.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-datum-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreheat-datum-20261229.json)
