# What carries the Yolo Bypass flood?

At Woodland the measured width changes from about 55 metres in small
flows to over two kilometres at high discharge. Directly transferring
one width to every flow would misrepresent both. Even a two-level section
has trouble with the intermediate range. Water visible on a photograph can
include flooded fields beyond the active cross section. It cannot identify
the route or the volume by itself.

## Geographical support

The [boundary test](boundary.md) compares national hydrography and wetlands
with the earlier Landsat 7 sample. The [source inventory](sources.json)
lists the queries, feature identifiers, dates where supplied, hashes and
pixel counts. The [USGS hydrography service](https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer)
returned 31 flowlines, four area polygons and no separate water bodies.
The [wetland service](https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer)
returned 28 features. No aerial photos were available from the queried NAIP
catalog for this footprint and 2009-10 interval. Hydrography edits can
postdate the flood. The wetland sources can include optical mapping.

Use the 30 m Woodland window and two observation screens from
tools/validation/delta_flood_drainage_20261230. Ranks use Landsat 5
frequency outside the target winter with ties broken by lower ground.
Landsat 7 provides the target. Both winters and the direct flows used to
predict area are historical development data. There are six passes at 65%
visibility and five at 80%. Only one pass is from 2011. The water tests
share an instrument and are not independent station measurements.

For each layer in [overlap](overlap.json) the first four counts give
visible pixels, observed water, isolated predicted wet pixels and those
isolated predictions observed wet. The next four repeat these counts
outside the layer. Isolation uses four-way paths to the upstream western
edge within the window. Distance is pixel-centre distance from a touched
pixel. The [entrance sensitivity](entrances.json) tests alternative
origins for the ranked fill. Physical channel labels select FType 336 and
460, leaving out 558 artificial paths and 334 connectors. Joint combines
those 336 and 460 lines, USGS polygons and mapped river or pond pixels.
Marsh here groups remaining wetland types including wooded wetlands.
One extra cell means 30 m, and east or west shifts mean 300 m without wrap.
None of those tests authorizes a hydraulic opening.

The [wetland comparison](hydroperiod.md) tests ordinal duration labels
directly. H, F, C, A are the tested ordering, with K unranked. The x suffix
marks the excavation sensitivity. Feature overlap uses the highest rank.
[Scores](duration.json) include pixel-centre versus all-touched mapping.
Known-area controls use the target flag fraction and explicitly cannot
predict area. Counts are false wet then missed wet. Pooled percentages
for map methods weight each pass equally over its own valid support.

## Direct measured sections

The [visit protocol](section.md) uses [USGS individual field readings](https://api.waterdata.usgs.gov/ogcapi/v0/collections/field-measurements)
and [USGS channel measurements](https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements)
for station 11453000. The catalog URL with an extra slash returned 404.
The canonical listing and both named collections returned data. The
[visit records](sections.json) retain local Pacific time, instrument,
reported offsets and physical checks. Convert feet by 0.3048, area by
its square, discharge by its cube. Flow is m³/s, width and local level
are m, section area m² and mean velocity m/s. No vertical reference was
reported for the local stage readings. Some measurements come from
different positions and equipment, and some report debris. Measurement
ratings do not constitute numerical confidence intervals.

No usable paired flood photograph coincided with a field visit. Comparisons
with a daily station mean cannot validate an instantaneous discharge.
The all set retains every measurement. Closure is a sensitivity excluding
visits with more than 2% disagreement between measured channel and total
flow or area times speed and channel flow. This post-inspection diagnostic
does not declare either record defective. No reading was corrected.

[Section tests](benches.md) and the [sloped alternative](ramps.md) use only
the measured channel flow at the withheld visit. Width, section area and
velocity are evaluated separately, in that order, by mean absolute error
and mean absolute natural-log ratio. Each visit gets equal weight. See the
[step results](geometry.json) and [sloping results](ramps.json).
Each split uses all visits from the two other winters. Fits can use later
observations than the test and are not issued predictions.

The rectangular baseline uses a 2 km wide channel and fixed resistance.
The single fitted rectangle instead uses median width. A split section
uses the largest gap in log width. The level version treats gauge height
as sharing an unknown zero, the area version uses a break between measured
areas. Conductance multiplies the integral of depth to power 5/3. For a
bank rising uniformly over height r, the added conveyance integral per unit
bank width equals the difference of the positive depths above the two ends
raised to 8/3, divided by 8r/3. Velocity always equals discharge over the
predicted total section. Independent measurement rounding and partial
channels can prevent exact agreement with the archived velocity.

The [earlier probe](earlier.md) was limited to the previously open 1986
regional flood season. [Both bounded queries](earlier.json) returned zero
observations. That absence is a coverage limitation. No new skill claim,
bank geometry, storage rule, calibration, operating change or release.

## Reproduction

Use Python with NumPy, SciPy and rasterio. From this directory set LIFT and
DRAIN to the prior raw caches documented in the lift and drainage studies.
Use two new empty directories CACHE and OUT outside the repository.
The first four calls request only the public catalog and observation data.
Exact checks need the original frozen responses, which can change on
refresh. The fifth call works entirely offline.

```sh
export PYTHONPATH="../delta_flood_drainage_20261230:../delta_flood_lift_20261230:$PYTHONPATH"
python catalogue.py "$CACHE"
python layers.py "$CACHE"
python visits.py "$CACHE"
python early.py "$CACHE"
python verify.py "$LIFT" "$DRAIN" "$CACHE" "$OUT"
```

The [verification manifest](verified.json) records code and numerical
checksums. The verification repeats map and section calculations,
compares eight outputs byte for byte, tests the numerical bank limits,
checks observation support and enforces cross-winter exclusions.
