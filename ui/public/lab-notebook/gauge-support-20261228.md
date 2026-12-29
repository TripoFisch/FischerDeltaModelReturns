# Where is the instrument relative to the modeled channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-support-20261228.html) · Delta salinity · 2026-12-28 · completed

The listed Middle River position falls on high terrain. Two sources put the station 91 metres apart.

## Question

Are a point sensor, a whole cross section and a flow measuring station seeing the same water?

## Method

Project eight conductivity stations to their own directed reach in UTM 10N. Compare mapped bed elevation at each instrument with the section trough using DWR 10 m data. Measure offset from the four independent USGS discharge sites. At each original station compare the existing reading with the map projection and a one-cell neighborhood in physical space, without shifting the model to match a result. Repeat on control and the two-gauge fallback.

## Measured

Retain original metrics. Report changes in location, sample disagreement and sign of paired change. Never choose a gauge coordinate by lowest error. If positions differ materially, require field confirmation or a new registered placement test.

## Results

The bed elevation at the alternate Middle River point is −3.95 m versus +3.57 m NAVD88 at the original. At Emmaton the station is about 127 m left of the model axis.

At both withheld river sites the sign of the original fallback gain survived all four longitudinal samples on the three active starts.

## Physics

A reference point, sensor inlet and section mean need not coincide.

## Prediction

Location sensitivity alone did not explain the tested river improvements.

## Decision

Keep the original scoring coordinates. Check actual intake locations and maintenance logs before moving stations.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

The 10 m terrain and station catalogs cannot identify the intake elevation.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Keep the original scoring coordinates. Check actual intake locations and maintenance logs before moving stations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-support-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-support-20261228.json)
