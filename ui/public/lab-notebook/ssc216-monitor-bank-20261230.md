# Is the Old River monitor measuring the same part of the river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-monitor-bank-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The two Old River reference positions are roughly 94 m apart. The stronger discrepancy is at Turner Cut, where one map location is on land.

## Question

Are point instruments and nearby sampling locations in deep, fast or sheltered parts of the mapped channel?

## Method

Project each reported point onto the original centerline. Inspect multiple connected cross sections with and without the independent mapped-water intersection.

## Measured

Check location and depth, station offsets, relative conveyance and sensitivity to surface elevation.

## Results

At Holland Cut the two positions were 4.1 m apart and nearly 90 m to one side of the mapped axis. Terrain elevation at the positions was minus 6.88 m compared with minus 4.09 m at the nominal point.

At Turner Cut both positions projected 186 to 188 hydraulic metres earlier than nominal. The overlay point lies outside mapped water at 4.0 m elevation. The USGS coordinate lies in water at minus 5.73 m.

The original script stopped because the independent sensitivity shoreline had no local segments. The revised diagnostic leaves those distances missing. Only the DWR terrain and separate map water could be compared.

## Physics

At Highway 4, the overlay projects 113 m beyond the registered position and the USGS location only 31 m beyond it. The calculated relative speeds at the central terrain cut were 1.00 and 1.17. Neither establishes a 20% speed error.

## Prediction

This is a geometry check. A point projected onto an axis cannot by itself identify the local depth of a sensor or resolve a sediment error.

## Decision

Keep all positions unchanged. Check instrument identity and compare the actual simulated cell samples before attributing a discrepancy to the map.

## Limitations

Archived boundary and flow records can include later revisions. Optical estimates are indirect. Three reused development windows do not establish live forecast accuracy.

Elevations use NAVD88. Surface height, roughness, velocity and placement are not established by these terrain profiles. The USGS sample point need not be the California sensing point.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 16:46 UTC.
- 2026-12-30 · Closed at 17:02 UTC. Keep all positions unchanged. Check instrument identity and compare the actual simulated cell samples before attributing a discrepancy to the map.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-monitor-bank-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-monitor-bank-20261230.json)
