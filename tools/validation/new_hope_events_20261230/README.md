# New Hope Tract in 1986

These are local, retrospective tests on the 2.1.4 ground block. No operational model was changed. No new reserved periods were opened. No hydraulic response was fitted to the event. Observed water area was used to estimate equivalent levels for a storage experiment.

## What the independent records establish

- The California Department of Water Resources [Bulletin 69-86, printed page 73 and figures 51 and 54](https://cawaterlibrary.net/wp-content/uploads/2023/06/Bulletin_69-86.pdf#page=82) describes a 20 February failure on the left bank near Thornton. A railway embankment temporarily held water before the tract flooded. The [North Delta account](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/wq_control_plans/1995wqcp/admin_records/part05/315.pdf#page=21) distinguishes structural failure here from overtopping elsewhere.
- The [DWR i12 historical levee inventory](https://data.ca.gov/%40california-department-of-water-resources/i12-levee-breaks-historic) lists a 1986 landside slip in reclamation district 348. We selected the single 1986 incident explicitly assigned to district 348 in the listed search window. The record supplies an approximate point, without measured opening dimensions, duration or timing. The [district plan](https://sjmap.org/oesfcm/eops/RD%20348%20New%20Hope%20EOP.pdf#page=8) identifies the tract and its reference gauge. An adjacent [2017 report near New Hope Road](https://sacoes.saccounty.gov/Documents/2017%20January%20Winter%20Storm%20AAR_IP%20FINAL_Publish.pdf#page=7) does not establish flooding inside the same levees.
- [CDEC BEN metadata](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=BEN) and [NOAA THTC1](https://www.cnrfc.noaa.gov/mobile/riverImage.php?id=THTC1&type=Obs) support the station-specific conversion. Subtract 0.75 feet from the historical reading before multiplying by 0.3048. The hourly peak from [CDEC sensor 1](https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations=BEN&SensorNums=1&dur_code=H&Start=1986-02-10&End=1986-05-31) was 18.31 ft on the source clock. NOAA reports 18.32 ft. Use the latter for the crest reference. The two products can share underlying measurements. Daily ranges are in station time. Station and breach are at different locations.
- The [USGS National Hydrography Dataset](https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer) supplies independent water polygons and named lines. The local display polygons and stream lines use © OpenStreetMap contributors via [Protomaps](https://protomaps.com/). Keep polygon support separate from line support. The approximately 10 m USGS [3DEP terrain](https://www.usgs.gov/faqs/what-projection-horizontal-datum-vertical-datum-and-resolution-a-usgs-digital-elevation-model) uses NAVD88 here. The current survey cannot measure the original failed structure or water depth in a channel.
- USGS Landsat 5 Collection 2 imagery, via [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2). The [QA_PIXEL flags](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands) exclude bits 0, 1, 3, 4 and 5. Bit 7 indicates water. The additional [LEDAPS check](https://www.usgs.gov/landsat-missions/landsat-4-7-surface-reflectance-quality-assessment) uses SR_CLOUD_QA bit 5 and excludes bits 1 to 4. Both use the same sensor.
- The 0.5 and 4 cm per year changes are stresses based on regional rates summarized by [Drexler and colleagues](https://ca.water.usgs.gov/pubs/Drexler%20et%20al.%20Wetlands%20paper%202009.pdf#page=2). Applying each for the whole forty-year interval to 2026 deliberately tests large changes. Survey acquisition can predate the model build. No rate was verified at New Hope. Neither the elevation variations nor the range across classifications is a statistical confidence interval.

## Coordinates and interpretation

Use the published 2.1.4 `Block.where` centre convention throughout, with 87,700 metres per degree longitude and 111,000 per degree latitude. Reconstruct the face midpoint with the same scales. The builder also has a latitude-dependent conversion in `ground.face_points`. The analysis freezes the published convention so the comparison speaks to the displayed cells. It does not decide between projections. An independent survey of the grid alignment remains important, especially on the eastern boundary. Coordinates and local planar distances inherit these approximations.

Only 3,024 modeled cells are scored. They span 30.18 square kilometres, about 7,458 acres. The district plan gives about 9,300 acres inside the district. Neither the sensor counts nor the volumes cover the entire district. We did not assign water on adjacent islands to this tract.

Landsat pixels are classified by centre. At least half a cell footprint needs usable pixels. A tract comparison requires 90 percent usable cells per scene. A majority water label takes strictly over half of usable pixels. The stringent count takes at least 90 percent. The three-date dry-to-wet-to-dry checks additionally omit tied labels. A water mark does not distinguish flood, small ditches, permanent ponds or irrigation. An observation gap never counts as evidence of dry land.

The spatial test fits a level on alternating 10 by 10 cell tiles and checks the remaining tiles, then swaps. A measured count selects the midpoint between ordered elevations on either side of that count. A zero count gives an upper bound at the lowest training elevation. The storage curve integrates positive water depth times area. For the finer representation a cell appears wet when a strict majority of its pixel centres would be submerged. The measured storage change is an **equivalent net loss** under a common level assumption. The rate includes anything that could change surface storage. Subtracting that rate in addition to current withdrawals, or adding it to agricultural returns, could count the same water twice.

The date-gap experiment uses two endpoint images. Its intermediate match is a reconstruction with future information. It provides no measured pumping capacity, breach exchange, cross-model result, or predictive forecast score.

## Replay from the project root

Use the recorded Python environment in `verification.json` with the project packages on the import path. Set CACHE to a private directory and GEO to the captured directory containing mokelumne.json and delta.json from the adjacent water support study. Use the geometry hashes in path.json. All raw images, service responses and archives stay outside the repository. Only the first group of commands needs public network access when the cache is empty. The source scripts fetch only the listed studies. Some live station pages and satellite catalogs change over time. Reproducing exact bytes requires the pinned inputs and a matching runtime.

```sh
D=tools/validation/new_hope_events_20261230
mkdir -p "$CACHE"
python "$D/fetch.py" "$CACHE"
python "$D/fetch.py" "$CACHE" autumn
python "$D/fetch.py" "$CACHE" mask
python "$D/stations.py" "$CACHE"
python "$D/elevation.py" "$CACHE"
python "$D/survey.py" "$CACHE"
```

Use the verifier with the private cache to preserve all original result files. It replays the scripts in a temporary directory and requires every result hash to agree. The following commands separately regenerate individual outputs in the working copy, so use a separate checkout for replacement sources.

```sh
python "$D/verify.py" "$CACHE" "$GEO"
python "$D/imagery.py" "$CACHE"
python "$D/baseline.py" "$CACHE" autumn
python "$D/path.py" "$CACHE" "$GEO"
python "$D/recession.py" "$CACHE"
python "$D/relief.py" "$CACHE"
python "$D/terrain.py" "$CACHE"
python "$D/bank.py" "$CACHE"
python "$D/storage.py" "$CACHE"
python "$D/mask.py" "$CACHE"
```

Initial registration of the evidence, imagery and path questions used a private notebook mirror during the research checkpoint. Those records entered the shared worktree before evaluating grid or image outcomes. Other questions were registered there directly. The sensor flags, hydraulic stage and modern terrain have different spatial and temporal support. No decision here enabled a solver parameter, new intake, or website deployment.
