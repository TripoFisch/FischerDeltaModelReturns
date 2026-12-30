# Water left behind as New Hope drained

The [1986 event record](../new_hope_events_20261230/README.md) identifies a documented landside slip, flood marks in Landsat 5 images, and much less water in May. This exercise asks how far the terrain alone can account for that retreat. It changes no ground levels, river returns, pumps or solver settings.

## What is held fixed

- The [earlier fine-surface control](../new_hope_events_20261230/storage.json) estimates a common water level on alternating 10 by 10 cell tiles on 21 March and 22 April. Integrate positive depth over USGS 3DEP ground to get two equivalent volumes. Interpolate volume to 6 April and check the other tiles. Swap the tiles and pool the disjoint checks. The 22 April estimate uses other tiles from the same image. There is future information in the 6 April reconstruction.
- All comparisons keep the same volumes and the published 2.1.4 grid convention, 87,700 m per degree longitude and 111,000 per degree latitude. Use the original permanent water exclusions and only modeled land. Water crossing the omitted district fringe is outside this test. [Earlier checks](../new_hope_events_20261230/verification.json) pin the original sources, code and control. The offline replay reads the five Landsat files and matches their entire label arrays before scoring.
- A wet mark requires a strict majority of terrain samples within its ground cell. The primary image label uses a strict majority of usable Landsat pixels. The earlier stricter sensitivity changes the observed threshold to 90 percent and repeats the volume fit. The model decision threshold stays the same in this stress test. At least half of a cell's image pixels must be usable. Scores omit unknown labels.
- Intersection over union divides correctly marked wet cells by all cells marked wet by either method. Cell counts in the two opposite tests can be pooled. Water volumes refer to the same terrain under two fitted levels and must never be summed across tests.

## What the geometry test means

For each terrain pixel find the lowest possible high point along any path to a designated drainage location. Include the elevation of both endpoints. The rising-priority search in [saddles.py](saddles.py) visits lower passes first. A completely disconnected pixel has an infinite pass. Starting with a level surface at elevation H, let z be a pixel's surveyed height and p its pass elevation. The minimum surface under the zero-local-loss assumption is

```
floor = max(z, min(H, p))
fixed volume = sum(area × (floor − z))
volume at receiving level h = fixed volume + sum(area × max(h − floor, 0))
```

As the receiving level falls, water below a pass can no longer reach that point. Invert the latter term with the existing volume curve. If the requested volume is below the fixed amount, the assumed conditions cannot produce it. The corresponding score is withheld. The late May comparison asks how many marks the floor alone would leave. It supplies no operating schedule. No second withdrawal is made from a model.

Select the lowest pixel of the largest patch below the equivalent 22 April surface, or the corresponding pixels of the four largest patches. The [district description](https://www.sjlafco.org/files/01ede9790/final-msr-county-reclamation-districts.pdf#page=101) motivates testing multiple locations. These minima do not identify any actual intake. Four-neighbour paths are primary. The eight-neighbour sensitivity allows passage around diagonal corners. Both the current bed and the old model cell boundary may differ from the 1986 landscape.

## Independent canal survey

The local waterway line layer, derived from © OpenStreetMap contributors through Protomaps, supplied no interior pixels on this mask. This does not rule out drains. The second test uses public-domain [USGS National Hydrography Dataset flowlines](https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6). [USGS feature specifications](https://www.usgs.gov/ngp-standards-and-specifications/cartographic-specifications-hydrography) distinguish canals and ditches, streams and artificial paths. An artificial path may simply carry mapped flow through an open water body. A canal can convey irrigation water in either direction. These features do not establish 1986 pump operations.

The initial 1,000-feature response was truncated and discarded. The [source receipt](lines-source.json) includes that failure, a complete list request and four nonoverlapping requests. The four sets had exactly the expected object IDs. All 1,933 records refer to the full terrain query box. Only interior pixels count as accessible. Rasterize every touched pixel at its existing terrain elevation, retaining the principal low point. The separate broad test adds stream and artificial paths. No channel was carved or lowered. Treating every such pixel as an ideal receiver is deliberately generous.

The negative controls shift each raster by 18 rows north or south and 23 columns west or east, about 200 m in each direction. Translate before clipping to active ground, without wrapping. The number of supported pixels can vary. They test whether the actual placement matters beyond the general density of potential drains.

## Pixel support test

The third question keeps all common-surface volumes exactly fixed. Use the individual Landsat 5 Collection 2 [QA_PIXEL flags](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands) and [original event scene receipts](../new_hope_events_20261230/imagery.json). Rebuild each measured label before any comparisons. No satellite brightness or measured water labels enter the simulated wet or dry classification. Image validity determines which predicted pixels enter the comparison.

1. For each usable 30 m pixel, locate the survey sample containing its centre. In the second alternative, transform every fine elevation sample centre to the sensor grid and count it in exactly one 30 m pixel. A strict majority under water classifies that pixel as wet.
2. Require the centre to be on active ground and at least half of the survey samples to be on this ground. If any usable pixel in a cell lacks support, both alternatives keep the whole-cell control for that cell. Report the supported-only subset alongside the full comparison.
3. Vote across the same usable pixels as in the observation. Repeat with all model pixels in fully supported footprints to check cloud sensitivity, always scoring against the original observed labels. The 90 percent sensitivity repeats the earlier test of stricter observed marks with unchanged model majority rules.

These approximations do not reproduce a sensor's optical response, atmospheric effects, vegetation or measurement noise. The stricter observational label changes what counts as wet. The effect of applying the same stricter cutoff to both model and observation is an open question.

## Results at a glance

Mistakes are counts of cells with a mismatched wet or dry label. The tests use all 2,776 eligible cells on 6 April and 3,024 on 22 April. Missing values indicate that the assumed storage floor made the required water volume infeasible in at least one half of the test.

| Method | 6 April | 22 April | 6 April, stricter observation |
| --- | ---: | ---: | ---: |
| Common surface | 103 | 150 | 180 |
| One low point | 317 | unavailable | 486 |
| Four low points | 193 | unavailable | 268 |
| USGS canal and ditch access | 110 | 180 | 193 |
| Landsat pixel centre | 96 | 156 | 183 |
| Landsat pixel footprint | 88 | 155 | 184 |

All candidates missed at least one acceptance test. Even where ideal canal access relieves excess storage, no measured operation or exchange rate can be inferred. The smaller error on the intermediate photo with the pixel method came entirely from changing the comparison geometry. No candidate enters an operating model.

## Reproduction

Use the project Python environment with assertions enabled. [Verification](verified.json) records versions, scripts and reproduced outputs of the first two studies. Set EVENT to the private prior [event cache](../new_hope_events_20261230/README.md) including states.npz and set LINES to a private folder outside the repository. The following is the only step needing public network access if the lines cache is empty. The source receipt contains exact queries, rejected first page, complete page counts and hashes. The live service can change over time.

```sh
D=tools/validation/new_hope_partition_20261230
mkdir -p "$LINES"
python "$D/source.py" "$LINES"
```

Disconnect networking. The first command repeats the storage and canal studies in temporary scratch and compares them with the original files. The second compares the pixel test with its own separately recorded checks and includes the code hash. Exact hashes require the same original caches. No station archive or forecast controls are needed.

```sh
python "$D/verify.py" "$EVENT" "$LINES"
python "$D/pixels.py" "$EVENT"
```

To see intermediate outputs individually, run the following offline. All three experiment programs check existing reports before accepting a replay.

```sh
python "$D/study.py" "$EVENT"
python "$D/lines.py" "$EVENT" "$LINES"
python "$D/pixels.py" "$EVENT"
```
