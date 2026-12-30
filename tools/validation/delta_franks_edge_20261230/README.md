# Where does the bed of Franks Tract end?

The [previous comparison](../delta_franks_shelf_20261230/README.md) suggested that treating every deposit as available to the deep current may exaggerate mud pulses into Holland Cut. Its result depended on whom we gave the shallow water. This follow-up draws that boundary without using display point locations. The area available to the two channels matters more than the difference between the two survey sources.

![Priority given to the flooded tract, sounded cells or marginal channels](edge.png)

**Reading the maps.** Blue and orange are the channel samples after assigning the pool. Greenish blue is reserved for the pool. The thin stripes on the middle map follow the survey coverage. Gaps show where the survey check lacks coverage. White circles show the model's seven opening nodes. The bars compare the surviving area to nominal width times length. The opening nodes are channel junctions and some sit beyond the mapped water used in this elevation cut.

## Where the geometry comes from

- Use the [DWR 2025 terrain and archived channel paths](../delta_turner_maps_20261230/README.md) with wet ground connected to junction 102. The water mask comes from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Protomaps](https://protomaps.com/). Treat all bed and water levels as metres NAVD88. Channel 121 lies to the east and 264 to the south. Use a single nearest channel within half a nominal width. Exclude the ends beyond the transverse cut. The archived seven opening nodes define a convex hull. Inside it, seed the largest patch at least 280 m from dry ground, the wider of the two nominal widths.
- Expand along four-connected wet cells until the archived pool area of 13.172 km² is filled. Each step costs the mean of its two cell weights. Use one plus local depth divided by nominal depth raised to the 5/3 power. Deep passages are then more expensive to claim for storage. This is a geometric hypothesis motivated by conveyance. It does not solve for momentum. Test unit cost and a second water level of +0.5 m separately.
- Reserve the two channel strips before the pool as an opposite limit. Both original depth profiles matched the [earlier split](../delta_franks_shelf_20261230/geometry.json) exactly. The full strips recover 101.7% and 97.3% of the integrated hydraulic channel volumes at 0 m but only 87.6% and 82.6% of their areas. Giving the pool priority recovers just 53.4% and 53.5% of those channel volumes. On that footprint, the two sampled mean depths exceed the hydraulic estimates by 1.65 and 1.44 m while the pool is shallower than its nominal prism. A single vertical offset cannot reconcile them.
- Compare [DWR's April 2018 acoustic survey](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_SingleBeam_Bathymetry/FeatureServer/27) using [the archive of 50 m bins](../../../regions/sf-bay-delta/bathymetry/franks_tract.json). Its 714,639 soundings occupy 5,007 bins. At 5,006 usable centers the 10 m terrain is on average 0.088 m lower. Mean absolute difference is 0.182 m and 90% lie within 0.35 m. Different vintages, sampling scales and potential source overlap limit this check. The single missing center is retained in the bin summary. Assign any wet pixel within 25 m of a center to the pool. This covers only 7.84 km². It bounds uncertainty without defining a full pool. Repeat with a depth break at the mean depth of wet bins, 1.483 m.

## What the storage check caught

The archive lists a floor at −2.363 m and an area of 13.172 km². A rectangular prism with those dimensions would hold 31.13 million m³ up to zero. The first terrain estimate holds 22.04 million. Neither number is the active volume table. The [adopted bathymetry calculation](../experiments/results.md) reports a surveyed 18.9 million m³ below zero. It replaced an older 35.7 million estimate. The [region settings](../../../regions/sf-bay-delta/dsm2.toml) use surveyed rows below zero and retain the original rows above. The cached water includes solved volumes but its grid has no pool level table.

Applying the archived survey integration below zero, with the published volume rounded to the nearest 0.1 million m³, gives **12.57 to 12.63 km²** at zero. Repeating the geometry at these areas places the terrain volume 8.8 to 9.3% above the surveyed estimate. This passes the ten percent pool check. The channel area still misses the 90% rule in both allocation orders. For an additional check, divide solved pool volume by the archive area and subtract the median simulated channel level at the seven openings. Mean apparent depth at zero is 1.374 to 1.377 m. That approximation assumes constant area and negligible head drop. It is incompatible with the nominal prism and closer to the acoustic estimate. No independent pool gauge was available here.

## What moves

Use [separate deposits](../delta_franks_shelf_20261230/mud.py) on deep and shallow parts of the existing cells. Divide the untouched total discharge according to area times relative depth to the 5/3 power to estimate stress. Preserve total water and normalize water shares by surveyed relative depths. Split deposits by bed area, cap erosion by each stock, and remix suspended material every five minutes. Neither geometry nor deposition adds a second pool or changes transport at a node. Sampled terrain controls fractions only. Cells with fewer than ten surveyed pixels or a single depth class keep one stock.

The main trial assigned an average 126,000 to 127,000 m² of channel 121 to the shallow bed on the solved surface despite only 44,100 m² of shallow samples. On 264, it assigned about 151,000 m² with just 63,100 m² sampled. The nominal cap reduces this exaggeration, although changing surface area can exceed that cap by several percent. A final diagnostic uses the recovered 12.60 km² central survey area and caps each fraction against that cell's largest simulated surface. It bounds support using future modeled states and cannot be issued as a forecast.

## Paired retrospective errors

The first three columns give Holland Cut root mean square error in estimated mg/L. The last two give mean absolute and root mean square error averaged over five stations. Give each station equal weight after averaging its supported starts. The last-reading comparison below applies at Holland only.

| Geometry and bed | Oct 18 | Nov 2 | Nov 19 | Five-site MAE | Five-site RMSE | Stations losing over 1% |
|---|---:|---:|---:|---:|---:|---|
| Original | 1.795 | 3.770 | 3.121 | 3.502 | 6.261 | Reference |
| Depth-weighted edge | 1.503 | 3.128 | 2.507 | 3.376 | 6.164 | None |
| Distance only | 1.370 | 2.938 | 2.305 | 3.337 | 6.131 | None |
| Higher water cut | 1.535 | 3.188 | 2.613 | 3.391 | 6.176 | None |
| Nominal area cap | 1.619 | 3.441 | 2.792 | 3.435 | 6.208 | None |
| Sounded circles | 1.281 | 2.755 | 2.130 | 3.305 | 6.104 | Rio Vista and Old River |
| Sounded circles and survey depth | 1.339 | 2.896 | 2.260 | 3.330 | 6.124 | Old River |
| Survey area and strict channel cap | 1.487 | 3.172 | 2.566 | 3.386 | 6.169 | None |
| Last Holland reading | 0.556 | 0.823 | 0.506 | — | — | — |

Every new run improved Holland's three tests, including variations within paired 25-hour blocks. The depth-weighted case reduced Holland RMSE 16.3%, 17.0% and 19.7%. Its shallow bed accumulated 80 to 124 tonnes on 121 and 46 to 93 tonnes on 264. These are simulated gains. The Holland signal still arrived roughly 161 to 253 minutes late at the weak 745-minute component. The circles-only test gives the largest local gain but on November 2 raises Rio Vista mean absolute error by 1.118% and Old River root mean square error by 1.196%. Using the shallower survey break still raises Old River's error by 1.022%. The error screen and the geometry requirements are separate.

Use the [same frozen observations](../delta_mud_clock_20261230/README.md). These are optical turbidity measurements converted with site-specific relations, without a direct check on transported mass, sediment type or bed stocks. Retain 17,745 quarter-hour matches across the five gauges, including 3,892 at Holland. The centered Holland test uses 3,682 matches in 25-hour blocks with at least 90 readings out of 100. The first two replays begin at 08:00 UTC and cover 336 hours. The last begins at noon UTC and covers 332 hours. Old River has no October coverage and limited support on November 2. These dates informed the earlier hypotheses and use retrospectively reconstructed water and inputs.

**Decision.** Retain the original model. The independent limits support further work on separate bed inventories but fail the required spatial coverage. Before testing a new period or another region, reassign the missing channel margins using full surveyed bank sections at actual stage, with exclusive pool and channel areas, then check tide-driven lateral exchange. A fixed strip does not represent wetting and drying. Keep separate channel and pool budgets in the physical tests.

## Reproduction

Use the trusted environment and original three archived water caches from the [channel budget study](../delta_holland_paths_20261230/README.md). Set INPUT to the checked survey archive directory, W to the water caches, OBS to the optical observation directory and OUT to an empty working directory. Only load trusted hydraulic caches. Run from this folder.

```sh
export PYTHONPATH="$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python edge.py "$INPUT" "$OUT"
python edge.py "$INPUT" "$OUT" survey
python bounds.py "$INPUT" "$OUT"
python storage.py "$INPUT" "$W" "$OUT"
for name in geometry.json soundings.json bounds.json survey_edge.json storage.json
do
    cmp "$name" "$OUT/$name"
done
for day in 10-18 11-02 11-19
do
    python margin.py "$W" "$OUT" "$day"
done
python ../delta_franks_shelf_20261230/grade.py "$OUT" "$OBS" "$OUT" cost distance higher_edge limited sound sound_floor strict
python map_edge.py "$INPUT" "$OUT"
for name in edge.png results.json summary.json
do
    cmp "$name" "$OUT/$name"
done
python check_edge.py
```

The solver reads the checked-in profiles after the equality checks. [Results](results.json) include each station and matched period, both weeks, paired 25-hour statistics, optical controls, signed transfers and per-patch stock changes. Shallow precedes deep in two-element arrays. The [summary](summary.json) applies the error safeguards. [Terrain](geometry.json), [soundings](soundings.json), [hydraulic sections](storage.json) and [survey limits](bounds.json) retain the failed physical checks. The recovered [survey footprint](survey_edge.json) stores the uncapped profile before taking the largest simulated area in each replay. The nominal target in the terrain records describes the simple prism only.

Fresh October 18 primary and November 2 strict runs matched concentrations, stocks, signed transfers and ledgers byte for byte. All seven numerical records and the map regenerated identically. The maximum relative sediment imbalance over 21 replays stayed below four parts per billion.
