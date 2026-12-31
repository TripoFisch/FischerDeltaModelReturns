# Martinez shelf and meter audit

**The default meter range is on the channel side of the shelf. Its exact depth and beam orientation remain open.** Two independent track segments bracket the location but leave a gap through the pier itself. Replacing the chart with the full older profile worsened the measured current comparison. Keep the current model.

## What we could verify

The pier edge runs at about 60° true on the [2022 California NAIP image](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022_4Band/ImageServer). The observed face line from the chosen endpoints gives 59.9°. The water-facing normal is approximately 330°. The [NOAA station benchmark description](https://tidesandcurrents.noaa.gov/benchmarks/9415102.html) also places its gauge at the northwest edge. The current instrument and the water-level gauge are separate instruments.

The [NOAA CO-OPS header definition](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html) does not establish which north convention applies to this deployment. The 240 records on 20 June 2026 all report a 56.8° heading. If this angle represents an along-wharf axis relative to true north, the corresponding water-facing normal is 326.8°. It could also use a different instrument frame. Treat the orthophoto as supporting a rough direction, without pretending it resolves submerged hardware. The API returned no additional usable header days in this sample. Several requests timed out. That does not establish a gauge outage.

A useful check comes from the outermost of the [station's 32 lateral ranges](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/s06010.json?expand=deployments,bins). The reported median roll had magnitude 3.2°. If interpreted as a rising angle toward the outer range, its effect would be about 7.2 m there. On 20 June, 239 six-minute current samples had verified water levels bracketing them by three minutes. The assumed fixed transducer would sit 3.83–5.37 m below the water. Both simulated rays would have left the water on **all 239** of those outer-bin samples under either distance convention. Yet current vectors were recorded at every one. The simple rising interpretation fails a physical check. It cannot be used to improve a score or discard measurements. This says nothing definitive about actual instrument health.

## How far away are the soundings?

The [DWR single-beam service](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_SingleBeam_Bathymetry/FeatureServer/3) provides a US Army Corps of Engineers San Francisco District survey by Sea Surveyor, Inc., with survey control by Bestor Engineers. Its 4,838 local rows include 1,094 additional copies of existing XYZ triples. Deduplication left 3,744 XYZ triples at 3,742 distinct points. Both gap rules found 14 long cross-channel segments within 19 inferred runs. No original line identifiers were available.

| Location | Nearest USACE sounding |
| --- | ---: |
| Pier reference | 114.0 m |
| Nominal 65.01 m range, 330° normal | 99.8 m |
| Deep mesh vertex, 13.43 m | 124.0 m |
| Corner associated with the earlier interpolation loss, 3.08 m | 367.6 m |
| Third mesh vertex, 9.45 m | 4.6 m |

At the original 9.189 m shelf contour, two tracks crossed the break 198 m westward and 410 m eastward along the wharf. Their crossings lay 20.4 m and 19.6 m behind the pier line. A deep-only segment passed closer to the meter without reaching the shelf. Interpolating the two crossing positions places the break roughly 85 m behind the nominal current sample. The original local chart places it much closer to the pier reference. Neither inferred position is a sounding at that location.

### Datum, survey age and reuse

- The [local tidal datum](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9415102/datums.json?units=metric) places mean sea level at +1.046 m and mean lower low water at +0.175 m on NAVD88. For elevation Z, estimated depth below local mean sea level is 1.046 − Z in metres. The earlier Golden Gate approximation used 0.969 − Z. Crossings keep the original NAVD88 elevation, equivalent to 9.266 m local depth.
- DWR documents NAVD88 vertical control. The original horizontal numbers match California State Plane Zone II survey feet to about 1.28 m relative to the API's geographic coordinates. The geographic coordinates drive the join. DWR's vertical field is labeled elevation without a separate unit in the metadata examined. At 3,273 positions having independently measured NOAA chart elevations, interpreting the soundings as feet gave a median absolute mismatch of 0.45 m, compared with 30.36 m under a metre interpretation. Survey feet are therefore a provisional interpretation. At the other 469 positions the median difference under this interpretation was 1.24 m.
- The service label is 200201. Its [metadata title](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_SingleBeam_Bathymetry/FeatureServer/3/metadata?format=default) includes 20050623. A [USGS catalog](https://cmgds.marine.usgs.gov/catalog/pcmsc/DataReleases/ScienceBase/DR_F7GH9G27/SFBayDeltaDEM10m2016.html) identifies a related ship-channel survey by the same contractor in August–December 2004. Treat the exact collection date as unresolved. The local NOAA raster contributor table has no matching USACE single-beam survey. A second DWR layer of early NOAA data and USGS mosaics were excluded as independent checks because sources can overlap.
- Chart estimates derive from the [NOAA Office of Coast Survey BlueTopo product](https://nauticalcharts.noaa.gov/data/bluetopo_specs.html). USACE and NOAA source data have varying quality and age. No derived results here are suitable for navigation.

## How changing the geometry affected the current

These are two-hour vector errors at the default range in cm/s against 2,066 historical matched times after spin-up. Lower is closer. Both parent fields use the stored depth-averaged NOAA analysis. The Sturgeon column applies its historical discharge correction. Both receive the same measurement treatment. This cannot establish operational forecast superiority.

| Calculation at nominal width | Sturgeon | Uncorrected source |
| --- | ---: | ---: |
| Chart bed, Gate reference and deployment height | 22.95 | 22.64 |
| Chart bed, local reference and deployment height | 22.93 | 22.62 |
| Replace the common 111 of 151 strips with the two bracketing historical lines | 23.56 | 23.15 |
| Chart bed, fixed elevation over range-specific depth | 22.74 | 22.46 |
| Fixed elevation and transfer the neighboring contour discrepancy | 22.67 | 22.41 |
| Fixed elevation and transfer the neighboring contour positions | 22.87 | 22.55 |

The last two approaches move the break in opposite directions. The first assumes the discrepancy persists through the pier, while the second assumes the actual contour line extends between measured crossings. The transferred discrepancy reduced the fixed-elevation error by 0.075 cm/s, with a 14-day paired block range of 0.060–0.090 cm/s improvement. Transferring absolute positions increased it by 0.124 cm/s. The nominal section lacks a measured landward anchor, and the doubled width shows the same tradeoff. These paired intervals reflect the sampled days and exclude survey bias or geometry selection.

The separate two-beam test combined spatially separated velocities from the actual published triangle mesh. All eight hypothetical alignments gave worse results than their paired point estimates. The nominal case was 28.57 versus 28.33 cm/s. These controls use interpolated currents and differ from the section-based calculations above.

### Transfer to other instruments

Holding section transport fixed and using the chart depth at each measurement range improved the nominal-width primary estimate in both northern comparisons. Southampton changed from 14.74 to 14.70 cm/s. Oakland Outer worsened from 20.16 to 20.17 and Oakland Inner from 13.70 to 13.89. At Inner, the average across individual bins improved from 12.73 to 12.12 despite the loss at the designated primary measurement. The four-site result remains mixed. The measured depth of the actual local beam profile and a deployment drawing are more useful next steps than choosing a roll sign from the scores.

## Reproduction

Read [PLAN.md](PLAN.md), [SUPPORT.md](SUPPORT.md), [TRACES.md](TRACES.md), [DYNAMICS.md](DYNAMICS.md), [HEIGHT.md](HEIGHT.md) and [PORTABILITY.md](PORTABILITY.md) for the registered choices. Start from the root of the same project checkout with the [original profile study](../bay_current_layers_20261231/README.md) complete and its private source cache and archive under SCRATCH. Include pyproj and the earlier numerical and geospatial dependencies in the Python environment. Use fresh output directories only. The NOAA water-level recovery on MLLW supplies the checked six-minute record. The original MSL request failed and its receipt is empty.

```sh
set -eu
P=tools/validation/martinez_shelf_20261231
R=tools/validation/bay_current_layers_20261231
Q=tools/validation/bay_exchange_20261231
export PYTHONPATH="$PWD/$P:$PWD/$R:$PWD/$Q:$PWD/python:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
D="$SCRATCH/martinez219"
OUT="$SCRATCH/martinez-results"
mkdir "$D" "$OUT"
for job in catalog soundings sensor headings june low_water
do
    python -BPs "$P/$job.py" "$D"
done
for trial in traces dynamics height transfer
do
    python -BPs "$P/$trial.py" "$SCRATCH/mesh-history" "$OUT/$trial.json"
done
```

Use the frozen acquisition files for exact reproduction. Source URLs, retrieval times and hashes are in traces.json and height.json. The published files contain aggregates. Do not add the local orthophoto, status files, raw soundings or unprocessed station series to the evidence directory.
