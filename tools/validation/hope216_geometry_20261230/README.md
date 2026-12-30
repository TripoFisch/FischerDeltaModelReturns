# Which edge of New Hope should hold water?

A survey places the modern levee only about 9 m from the reported 1986 failure. Its crest is much higher than the coarse elevation service shows. Most of the newly supported flooded pixels, however, lie within one Landsat pixel of the **existing model edge**. A modern administrative boundary and higher terrain resolution alone cannot settle what filled in 1986.

The prototype in [storage216.py](storage216.py) makes a narrow extension possible without quietly creating water. It has no geographic constants. The application in [boundary216.py](boundary216.py) supplies the terrain, measurement scale, land footprint and barriers. Neither file runs in the released solver. All trials are local development studies using a previously opened flood. No reserved event, production data, active setting or website changed.

## Where the evidence came from

* [DWR Bulletin 69-86, PDF p. 82](https://cawaterlibrary.net/wp-content/uploads/2023/06/Bulletin_69-86.pdf#page=82) describes the breach and failure of a railway embankment. The [previous investigation](../new_hope_history_20261230/README.md) explains what is known about drainage. No pump operating record is inferred here.
* OCM Partners, accessed 30 December 2026. [2017 CA DWR Lidar DEM, Sacramento Delta, CA](https://www.fisheries.noaa.gov/inport/item/65520), 9 December 2017 through 21 January 2018. The [source metadata](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/CA_Sacramento_DEM_2017_9368/ca2017_sacra_dem_m9368_met.xml) identifies the half-metre product. [The survey report, pp. 43–48](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/8834/supplemental/CA_Sacramento_Lidar_2017_B16_Lidar_Project_Report.pdf#page=43) provides the independent check tables. Convert NAVD88 US survey feet exactly by multiplying by 1200/3937. The check tables have horizontal EPSG 3717 coordinates in metres. Their agreement regionally does not measure New Hope in 1986.
* [USGS 3DEP source receipts](survey.json) pin the one-metre terrain. It and the NOAA product share survey lineage. The 7,500 by 7,350 m window in EPSG 26910 contains 55,125,000 valid one-metre samples. Centimetre quantization changes each height by at most 0.00501 m. Survey ground has NAVD88 metre elevations. The original exported elevation-service grid covers 0.0001 degrees per pixel. We use its cell centres, area approximation and the corrected longitude scale from [the earlier study](../ground_projection_20261230/after.json). The modern permanent-water mask is excluded from ground storage.
* [San Joaquin County Public Works district map](https://www.arcgis.com/home/item.html?id=767bf13edd4e47cbb835e0f6bf967f9a) defines an administrative envelope for RD 348. [National Levee Database public map](https://www.arcgis.com/home/item.html?id=87acff1ba86c40098b59472292de3d11), county [railways](https://www.arcgis.com/home/item.html?id=651c893449034917a54bd6d456b5e287), [2019 street inventory](https://www.arcgis.com/home/item.html?id=4f71b7246bc64dd4912e7eccde24a0df) and [cross drains](https://www.arcgis.com/home/item.html?id=4ebe4156adc3478c90c3b2f4ceb0ac77) are location screens. National Levee Database geometry comes through the public ArcGIS service. Alignment and embankment lines overlap, so we take their union. The [USGS hydrography acquisition](../new_hope_partition_20261230/README.md) distinguishes mapped canals from conveyance inferred elsewhere. A crossing alone says nothing about flow direction, open gates, pump availability or 1986 operation.
* [Landsat event receipts](../new_hope_events_20261230/README.md) and the [earlier optical checks](../delta_flood_front_20261230/README.md) supply dates, imagery and physical controls. For each Landsat 5 pixel we exclude fill, dilated cloud, cloud, shadow and snow using QA bits in mask 59. The water flag uses bit 7. The secondary LEDAPS layer excludes mask 30 and reads bit 5. Surface reflectance equals 0.0000275 times the digital number minus 0.2. The [alternative-label test](flags.json) requires both physical reflectances in [0, 1] and a positive sum. Its spectral water flag has green greater than shortwave infrared. These labels share imagery. They can detect sensitivity to the classification rule but cannot independently verify the flood.

## What changes in the calculation

For every candidate cell outside the model, find the lowest pass to an unobstructed core cell. Each step crosses a shared face and pays the higher of the two ground elevations. The lowest possible maximum along a route is its connection level. The prototype stores only the volume **above that level**. Unreachable pixels contribute nothing. It leaves pocket water below a saddle unrepresented, avoiding a sudden jump in storage. This reversible approximation has no trapped-water memory, travel time or breach flow. It cannot tell us the timing of a real opening.

At stage h each accessible pixel stores its area times the positive part of h minus its effective bed. The old core stores exactly as before. Sorting the beds once gives a piecewise-linear volume curve. Inverting that curve balances remaining water after one net loss. Tests include a sealed route, competing sill heights, an isolated depression, a rotated grid, empty supply and a filling and draining cycle. Mapped lines block only proposed extensions. No existing interior flow is deleted.

The [first control](conservative.json) spends an unchanged volume on the core and added margin. On 21 March the margin accounted for 135,515 m³ and the level fell 5.7 mm. Core classifications worsened by 27 pixels while fringe errors fell by 58. A further [earlier-input test](future.json) separates unchanged starting volume from unchanged observed starting level. At the latter, initial volume includes the new fringe and rises by up to 139,648 m³. Neither interpretation is interchangeable with a measured starting volume.

The [balanced test](balanced.json) recomputes both earlier volumes at the same measured-equivalent levels before estimating the loss. Each earlier pair fits levels using one set of alternating 10 by 10 cell tiles. Predictions are scored in complementary tiles, extending the tile index across the outer margin. Each target pixel counts once in a pooled date. Stages come from earlier core observations only. Scores use clear land that appeared dry on both 26 September and 6 November 1985. The first target uses 14 and 21 March 1986 to predict 6 April. The next two advance one image at a time. The 8.495 m³/s fixed loss is a pre-existing emergency drainage scale from an analogue. The second loss is the inferred net decline in storage. Neither is a measured New Hope pump rate. The same net decline is never debited twice.

| Issue and target in 1986 | Usable pixels | Fixed loss, original to mapped | Inferred loss, original to mapped |
| --- | ---: | ---: | ---: |
| 21 March to 6 April | 33,765 | 992 → 959 | 4,869 → 4,849 |
| 6 April to 22 April | 38,353 | 1,394 → 1,350 | 1,672 → 1,665 |
| 22 April to 8 May | 38,358 | 32 → 32 | 32 → 32 |

The numbers are wrong 30 m pixel classifications after nine equally spaced sub-samples per pixel. A second optical rule averages the central fraction with four half-pixel shifts, weighting the centre by one half. A strict majority denotes water. The fixed-rate calculation made **more false wet** calls on both April dates despite fewer total mistakes. With inferred loss, interior errors rose by one and nine pixels. A northward shift of 15 m reversed both inferred gains. The central benefit beyond a one-pixel strip was at most one pixel. Neither rate estimates the actual 1986 evacuation. Consistent accounting and alternative water flags support further testing. These results do not warrant widening the operational shoreline.

The volume-only attribution spends the candidate remaining volume in the core. The uncounted attribution displays the added margin at the old core stage, without paying for it. It can imply up to 138,504 m³ of unbacked water. These deliberately inconsistent controls help attribute changes and must stay out of the solver.

## Reproduction

Each named Markdown plan carries its registration time. [checks.json](checks.json) pins the plans, code, calculation results, prior event checks and environment. Exact replay assumes archived inputs and library versions. Do not rerun the earlier historical scoring writers over corrected outputs.

Set SURVEY to an empty private directory outside the checkout. Use a separate archive tree with sibling directories hope, partition and floodfront. EVENT points to its hope directory. The earlier event, partition and optical guides listed above describe how to acquire the existing open data. Keep the original event directory and the files partition/new-hope-lines.geojson and floodfront/1986-04-06-{green,swir16}.npy. The earlier studies are read-only.

Only acquisition uses public services. From the repository root in the research environment with the project packages available, run the following. Use a previously captured cache if the catalog or service has changed. An altered source must be reviewed explicitly.

```sh
D=tools/validation/hope216_geometry_20261230
mkdir -p "$SURVEY"
for task in surveys metadata coastal windows coverage probes strips west papers polygon controlsites
do
    python -B "$D/$task.py" "$SURVEY"
done
python -B "$D/points.py" "$SURVEY" "$EVENT" fetch
```

The optional agencies and discover scripts document how the feature services were selected. Directly querying polygon and controlsites uses the pinned service and layer names. The table reader uses limited HTTP ranges for pages 43–48 of the lidar project report. No full source document, personal contacts or raw map data belongs in the repository.

Then disconnect external access and run the common replay. This requires the project code from 2.1.5, the files here, the matching native package, and the earlier studies. Leave Python assertions enabled. Each calculation is a separate process because earlier survey helpers load one event at import time.

```sh
python -B "$D/verify216.py" "$SURVEY" "$EVENT"
```

The verifier checks all ten JSON outputs byte for byte, reruns the portable storage examples, checks old receipts before and after execution, and verifies core losses and aggregate gains. The source package contains no raw imagery, original report pages, operating records, processed elevation tiles or credential material.

### Unavailable or failed checks

* Several historical metadata URL variants were unavailable. The coverage step uses the product-specific metadata file. The 2023 levee tiles provided no usable samples in the native probes or the profile windows. A low-resolution preview missed one 2017 tile despite valid native data. The northern profile needed a second strip. A western NOAA neighbour supplied the final 49 samples.
* The general survey PDF exceeded the range budget during exploratory reading. Whole-document extraction produced image warnings in the other report. The six check-table pages parsed directly. The independent site count for the model interior was zero. A second agency district query returned no feature at the seed, so it cannot independently confirm RD 348.
* Early harness checks exposed different permanent-water denominators, a corrected-grid pixel count, a date index and a synthetic integer mask. The final assertions explicitly test these conventions. An early script name collided with an older relief script. Its output remained byte-identical. The renamed script and prior event receipt check guard the final replay.
* The cached secondary flag covers both April dates. The reflectance pair covers 6 April. The May dry image has only the original QA flag in this archive. Unavailable alternatives are left unscored. A separate surveyed wetting and recession event with recorded stage, crossings and removals remains the decisive next test.
