# Water remains in the Yolo Bypass, but where?

At Woodland the model routes water from the Cache Creek side of the bypass
into the Tule Canal. A floodway at this scale can test whether a recent crest
helps identify water still on the ground. It cannot identify a pump or a gate
at New Hope. No field observation here changes a solver, operating setting,
release or forecast score.

## What survived the checks

1. [Initial window](plan.md). In January to May 2011 there were only 79
   approved daily flows and two usable overlaps. The support threshold was
   four. Missing discharge remained unknown.
2. [Other winters](years.md). Added 1998 and 2006, with 123 and 126 daily
   measurements. Of 26 photos, 12 were sufficiently clear and six also had
   measured discharge. One winter at a time was withheld. The three-day
   tail lowered average absolute error in the share of wet ground from
   11.40 to 11.06 percentage points. A constant based on the other winters
   did better at 10.49. A single-day omission reversed the apparent gain.
3. [Entry geometry](spill.md). At the same estimated wet area, water entering
   the upstream western half on finer ground lowered mean disagreement from
   18.53% to 18.05%. A spatial pattern from other winters reached 12.03%.
   The measured ground rises abruptly near the gauge. The 3DEP surface has
   3,101 of 6,600 pixels at 3.89 m when rounded to centimetres. This is
   consistent with the hydro-flattened ground noted in the regional Yolo
   reach description. The data do not establish a continuous levee crest.
4. [Optical and tie controls](flats.md). Restricting historical patterns to
   equal heights gave 18.05% disagreement versus 18.56% over common pixels.
   Nearly the entire difference came from one date. On 13 April 2006 the
   gauge recorded about 2,070 m³/s daily mean. The water flag classified
   2,872 cells, green versus shortwave infrared 3,902 and green versus
   near infrared 3,351. This large ambiguity at high flow deserves a second
   sensor and surveyed ground before adjusting drainage.

## Observation and calculation details

Use [USGS station 11453000](https://waterdata.usgs.gov/monitoring-location/11453000/)
daily mean 00060 statistic 00003, ft³/s times 0.028316846592. The regional
anchor differs from the public station coordinates by 28.6 m. The common
window is 100 by 66 pixels (3,000 by 1,980 m), near this anchor, EPSG 32610.
The dates are the station days and Landsat daytime passes, without subdaily
alignment. [Landsat Collection 2](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2)
QA_PIXEL bits 0, 1, 3, 4, 5 exclude fill, dilated cloud, cloud, shadow and snow.
Bit 7 flags water. Extra clearance dilates exclusions two pixels. Spectral
checks require no QA_RADSAT flags, nonzero raw values and both sums above
0.0001 after scaling by 0.0000275 and subtracting 0.2. Vegetation, wet soil,
turbidity and mixed fields complicate interpretation. The bands share a sensor.
[USGS 3DEP](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer)
is modern terrain. Subcells are grid resampling, with no claim of a surveyed
submerged bed. Each estimate ranks the full window and scores visible pixels.
Using known wet fraction diagnoses placement conditional on the image.

The daily memory index is the larger of current flow and yesterday's index
decayed exponentially over 1, 3 or 7 days. It resets to measured discharge
on the first day and after gaps. This index has discharge units and is not a
water balance. Spill activation takes the smallest maximum elevation along a
four-neighbour path. Ranking at fixed area may split ties and need not leave a
connected mask. NW means north edge west of the anchor. The same study
also tests SW and NE edges as controls. The year split uses photos from other
years including later years. This is retrospective and cannot measure forecast
skill. Persistence uses only earlier clear photos from the same season.

[Source receipts](sources.json) give raw checksums. [Support](support.json)
lists every date. [Metrics](metrics.json) report equal-date mean absolute wet
fraction error, mean mismatched share and signed area bias in percentage
points. [Details](details.json) contains false wet and missed wet counts.
Paired rows use the intersection of the current and preceding clear pixels.
The [terrain](terrain.json), [side counts](sides.json) and [optical](optical.json)
files report errors in the order west false wet, west missed, east false wet,
east missed. Optical observed arrays report water and disagreements with
the flag. All scenes are development evidence. No chronology, benchmark or
hydraulic assumption is promoted.

## Reproduction

Use Python with NumPy, SciPy, rasterio and pyproj from this directory.
Set CACHE to a new, empty absolute directory outside the repository.
Retain the distributed details file to select the six optical dates. Set OUT
to a separate empty folder. The first commands use only public endpoints
and a temporary read signature. Archives remain on the research guest.
Refetches may differ in catalog metadata and updated observations. The exact
cache is required for the [byte checks](verified.json).

```sh
for y in 2011 1998 2006
do
    python fetch.py "$CACHE" "$y"
done
python bands.py "$CACHE"
python verify.py "$CACHE" "$OUT"
```

The verifier recomputes the flow and terrain products offline, compares
seven output files byte by byte and checks source hashes, controls and
training exclusions. Follow-up stages use the earlier published counts and all derived files must match in the completed run.
