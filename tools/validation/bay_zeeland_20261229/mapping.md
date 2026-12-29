# Why the east end misses the tide

The original model puts the Stavenisse gauge on the only path from Zierikzee to Marollegat. A tide in the real Eastern Scheldt can approach both stations on different waterways. The largest miss therefore tests the choice of pathways and storage as well as the nominal barrier opening.

![The original red route approaches Marollegat from the north, crossing measured shallow banks. Deeper water reaches the east from the southwest.](terrain.png)

## Follow the water through the existing model

The [connected-component extraction](../bay_dutch_20261229/zeenetwork.py) retains seven junctions and every linked channel, pool and gate. No river boundary connects to this component. There is one prescribed exterior at Roompot Buiten. Veerse Meer and Zandkreeksluis remain in the native domain. The seasonal sluice starts on its target without river input. It passes zero flow in these development runs. The separate surface calculation checks this assumption at every step.

| Channel | Length | Built profiles | Distinct source positions | Nominal width or reach feature |
|---|---:|---:|---:|---|
| Roompot to Zierikzee | 14.42 km | 11 | 7 | 31.26 km² active surface |
| Zierikzee to Stavenisse | 7.18 km | 6 | 5 | 13.82 km² active surface |
| Stavenisse to Marollegat | 16.47 km | 12 | **1** | 11.53 km² active surface |

The [geometry audit](geometry-audit.json) resolves copied sections recursively and checks their integrated areas against native section evaluation. In the eastern reach, eleven positions ultimately borrow the one at 11,981 m. At nominal mean water the computed top width is 700 m, while the stored bank-to-bank descriptor is 650 m. Every one carries the same 8,743 m² flowing section. The configuration offers a Western Scheldt fallback. No section in this instantiated component uses it.

Two additional storage areas of 155 km² and 115 km² hang at Zierikzee and Marollegat. The latter places the entire eastern volume behind the same repeated narrow profile. Stand-alone travel time estimated by length over the local shallow-water wave speed is 24.8 minutes on that last reach. It leaves out reflections, friction, storage and channel splitting. The modeled lunar tide takes 134 minutes from Stavenisse to Marollegat. The measured phase difference is about 11 minutes.

| Quantity in the Eastern Scheldt, excluding Veerse Meer | Current graph | 2019 survey |
|---|---:|---:|
| Mean-level area | 326.61 km² | 313.79 km² |
| Volume below reference level | 2.033 billion m³ | 2.770 billion m³ |
| Area at −1.5 m | 326.59 km² | 236.44 km² |
| Area at +1.5 m | 326.63 km² | 343.82 km² |
| Static volume difference between those two levels | 980 million m³ | 919 million m³ |

The area and volume errors have different signs. Replacing one total area would leave both the water depth and the timing problem unresolved. The last row is a standing-water storage contrast, not a measured tidal prism. Real stages differ across the basin. The survey row uses the largest four-neighbor water body separately at each level. In the hydraulic models, ownership is assigned once and flooded volumes are integrated locally, so water behind a sill can drain differently.

## What the map can establish

The source is Rijkswaterstaat's **Vaklodingen**, accessed via the [Deltares catalog](https://opendap.deltares.nl/thredds/catalog/opendap/rijkswaterstaat/vaklodingen/catalog.html). The [dataset account](https://publicwiki.deltares.nl/spaces/OET/pages/308413096/Dataset%2Bdocumentation%2BVaklodingen) explains the archive. From 15 [intersecting tile histories](tile-times.json), retain 11 tiles with the 2019 interior Eastern Scheldt source `_20190101_osch19biTT20.asc`. Five [tile requests](elevations.json) include a separate per-pixel source identifier. Bounding coordinates, exact grid alignment and each mixed source label are checked before assembling the basin. The reader accepts a single time, 625 × 500 tile cells at 20 m and the expected DAP2 variables only. Use RD New (EPSG:28992), metres, increasing north. No interpolated hole filling.

The archive metadata describes geoid-referenced elevation in metres, positive up. The [Deltares discussion of the surveys](https://publications.deltares.nl/1220339_004.pdf#page=55) and [Dutch survey description](https://www.esri.nl/content/dam/distributor-restricted/esri-nl/evenementen/esri-connect/presentaties/verbetering-geodata-ruimte-app-door-arcgis-pro-migratie.pdf#page=9) support the working NAP interpretation. The selected files do not encode a separately verified tidal-datum transformation. Treat these as approximate reference levels and do not infer centimetre survey precision from arithmetic budget closure.

Three interior gauges fall on connected nominal water at the actual published coordinates. The external gauge lies outside this basin, as expected. At the northern raster edge, 19 cells touch the boundary at reference level, three at −1 m, none at −1.5 m. Unknown shallow rim storage therefore remains possible. Another 3.84 km² below reference level is detached. Its exclusion prevents treating impounded pockets as freely exchanging canals.

The [PDOK 2019 orthophoto receipt](orthophoto.json) identifies the independent aerial check. Its visible islands, dams and branching support an entrance at each passage and two routes toward the east. The image cannot establish the elevations of submerged bars or the hydraulic split. It remains outside this repository. The [1991 Rijkswaterstaat account of sub-basin filling](https://www.deltaexpertise.nl/images/6/66/Veilig-getij-deel-1.pdf#page=31) offers historical context, particularly the reduced filling of the northern arm after the Philipsdam.

## Distinguish the receptor from the route

[Positions and wet intervals](terrain.json) show nine of 29 legacy-axis profiles intersecting more than one submerged interval. Two axis samples lack measured support and two cross a nonnegative bed. Each graph in the [route test](routes.md) uses one point per instrument. The original configuration repeats Marollegat with different approximate coordinates, both projected to the same last section. The surveyed versions bring Stavenisse and Marollegat within 1 m of the actual points on the reconstructed traces. The nearest channel comparison at Binnen still assigns a cross-sectional level 1.11 km from the bank sensor. Report any remaining error there as a combination of observation support, local gradient and hydraulic error.

![Each mapped colour is the area contributing to a hydraulic channel. Multiple entrance and mid-estuary connections appear progressively.](routes.png)

Each [partition](partitions.json) includes exactly 313,794,400 m² below zero, 349,687,200 m² of mapped floodable cells and 2,769,778,168 m³ of nominal volume. The area calculation counts each assigned 20 m square only once. The [computed profiles](profiles.json) keep these totals for every trial. A matching water budget cannot establish the local distribution of conveyance or prove the selected branch is stable under refinement.
