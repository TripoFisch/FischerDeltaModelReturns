# A flooded bypass as an independent test of New Hope bank storage

The [New Hope investigation](../hope216_geometry_20261230/README.md)
asked whether high water can reach low-lying ground from a mapped channel.
Here we take that same calculation to **Yolo Bypass near Woodland**.
We supply observed river level, then ask where water should be visible.
We compare it with separate images and an airborne survey. This is a
test of flood extent conditional on a measurement. It cannot establish a
forecast horizon, a pump rate or the volume exchanged.

## What transfers

On 20 usable Landsat scenes, connecting low ground to the actual canal
reduced disagreement from 23.56% for every low spot to 18.79%. A static
water map missed 21.60%. The result reversed against the static map in
2023, when that map missed 19.78% and the connected solver missed 21.88%.
The broad improvement hides a failure to distinguish wet fields from
conveying channels. The [per-winter scores](transfer.json) include
false water, missed water and comparisons using an alternate optical rule.

The [survey](geometry.json) has a shelf at 3.89 m NAVD88 covering
30,696 of the 59,400 ten-metre samples. Using the source grid as a bed
activates nearly the entire shelf at once. The [source laser
returns](cloud.json) give little independent support for bare earth here.
Their [flight times](flight.json) instead identify water on 12 March
2019. Two strips agree within a median 2.1 cm on common cells. But
[their coverage](waterline.json) stops more than 670 m from the gauge.
A half-metre difference from the station consequently cannot be
attributed to gauge error.

A [highway test](crossing.json) failed. A [local road and rail
comparison](rail.json) identifies a sharper difference close to East Main
Street. After [excluding both structures](corridor.json) along with the
interstate and nearby margins, the better sampled flight still shows a
median 45 cm step. The second flight lacks a clean pair under the
strictest screen. The next useful measurement would be simultaneous
upstream and downstream stages near these two crossings, bare-earth
transects outside flood conditions, and a measured section through
the openings. These results authorize no new wall, opening or loss
coefficient.

## How to read the comparisons

* The [station register](stage.json) contains only January through May
  2017, 2019 and 2023. Approved observations at USGS 11453000 bracket each
  image by at most 30 minutes. The [station reference](reference.json)
  and [second archive check](gauge.json) retain uncertainties in elevation,
  historical zero and clock. The two agencies may share an instrument.
* [Scene screening](scenes.json) keeps 20 of 38 candidate views. Clouds
  are omitted. The primary water label is the delivered water bit.
  The second requires green reflectance above shortwave infrared.
  [Radar matching](pairs.json) and [the five radar comparisons](radar.json)
  require an overpass within a day and corresponding levels within 10 cm.
  The 10 m radar centres shift by 5 m east and south. The independent
  backscatter measurement still uses optical labels from other winters to
  choose the threshold.
* [Field-section controls](widths.json), [spatial thresholds](activation.json)
  and [stage-area alternatives](curves.json) exclude the evaluation
  winter. Only the 2023 fold trains entirely on previous winters.
  All tests use the same registered 66 by 100 optical window. Stage is in
  metres, section area in square metres and discharge in cubic metres per
  second. High flow means greater than 100 cubic metres per second.
  Each 30 m prediction requires at least five wet 10 m cells. An error
  means a false wet or missed wet classification on an observed pixel.
  These repeated spatial samples are correlated. Small differences cannot
  be treated as independent statistical wins.
* [Federal histories](memory.json) cover nine dates after a service limit.
  [State support](statememory.json) extends to 18. The [same-support
  experiment](lag.json) shows why the original short sample can mislead.
  [Matched pairs](temporal.json) do not consistently respond to stage
  trends in the same direction. The [opening and drainage
  test](relay.json) checks a finite 72-hour memory and optional retained
  contact. It does not simulate trapped water volume. No result changes
  hydraulic settings, terrain, live forcing or the public shoreline.

Each question has a dated plan beside these files. The [offline
receipt](checks.json) pins all plans, methods and aggregate results.
The science notebook records the decisions and limitations separately.

## Source inventory

* [USGS continuous records](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous),
  [California YBY station](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=YBY)
  and [NOAA NCAT](https://geodesy.noaa.gov/NCAT/) supply the stage and
  reference checks. The seven legacy metadata requests in
  [the probe](datum216.py) failed. Do not substitute a station altitude
  for an observed gauge zero.
* The previous [field
  measurements](../delta_flood_onset_20261230/README.md),
  [Woodland window](../delta_flood_lift_20261230/README.md),
  [one-metre terrain](../delta_flood_drainage_20261230/README.md) and
  [hydrography](../delta_flood_boundary_20261230/README.md) supply
  independent source checksums and reproduction steps. This study
  uses the 198 by 300 median grid, four-face paths, fixed levee barriers
  and no inferred crossing. The road and railroad geometry is from
  [Census TIGERweb Transportation](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer).
  Source URLs for each agency layer are retained with the checksums.
* [Landsat Collection 2 Level 2](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2)
  and [Sentinel-1 RTC](https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc)
  supply the image comparisons. Landsat imagery courtesy of the US
  Geological Survey. Contains modified Copernicus Sentinel data from
  2017, 2019 and 2023. Sentinel-1 terrain-corrected data processed by
  Catalyst via Microsoft Planetary Computer. Dataset access conditions can
  change. Use only authorized archive access. Signed links are transient
  and are never placed in the evidence.
* [USGS lidar project
  inventory](../delta_flood_drainage_20261230/survey.json) identifies the
  Northern California Wildfires B5a project. Source file lengths differed
  from the catalogue. The accepted sample is restricted to tiles w2185n2034,
  w2185n2035 and w2185n2036. Headers specify LAS 1.4 format 6, adjusted
  standard GPS time, EPSG 6350 and EPSG 5703 in metres. GPS time exceeds
  UTC by 18 seconds during this acquisition. The decoder checks the
  survey interval before matching the one state station day.

## Replaying the evidence

Use Python 3.13.5 on x86-64 Linux with timezone data and the package
versions in [the replay receipt](checks.json). The wheel reader is
restricted to this interpreter and platform. From the repository root,
set STUDY_CACHE to the private source archive for this study and
EARLIER_ROOT to the parent of the earlier floodonset, floodboundary
and flooddrainage archives. Keep both directories outside this repository.
The test is offline. Leave Python assertions enabled.

```sh
D=tools/validation/hope216_margin_20261230
python -B "$D/verify216.py" "$STUDY_CACHE" "$EARLIER_ROOT"
```

The replay checks 22 plans, 40 scripts and 22 result files, verifies the
earlier bank algorithm, then independently reruns the calculations against
the retained observations. It checks exact receipts, not approximate
floating-point agreement on an arbitrary platform. The earlier studies
supply field and terrain files as detailed below.

* The floodonset directory supplies height.json, flow.json and sections.json.
  The floodboundary directory supplies area.json, flow.json and wetlands.json.
  The flooddrainage directory supplies bare.npz and lidar.json. Their
  checksums come from the earlier studies linked above.
* Source imagery, individual laser returns, station time series and binary
  wheels stay in the private archives. This study publishes methods and
  aggregate evidence only. Exact reproduction needs matching archive
  revisions. A new download of records, feature geometry or metadata
  with different bytes must be evaluated as a new receipt. Keep original
  study records unchanged.

### Obtaining an independent source archive

The following is the acquisition order for permitted public services using
a separate research cache. Use this only when the matching archive
is unavailable. Review provider limits before each step and stop on any
access or quota response. The historical federal 72-hour retrieval reached
a limit after nine cases. Those nine windows are fixed in the methods.
Do not fill in missing dates, switch identities or retry a restricted
service. The state study uses an independent archive and its own coverage.
The verify command above is the only command required for a replay.

```sh
python -B "$D/sources216.py" "$STUDY_CACHE" fetch
python -B "$D/hydro216.py" "$STUDY_CACHE" "$EARLIER_ROOT/floodonset" fetch
python -B "$D/images216.py" "$STUDY_CACHE" fetch
python -B "$D/images216.py" "$STUDY_CACHE" fetch spectral
python -B "$D/structures216.py" "$STUDY_CACHE"
python -B "$D/cdec216.py" "$STUDY_CACHE"
python -B "$D/reference216.py" "$STUDY_CACHE" fetch
python -B "$D/radar216.py" "$STUDY_CACHE" fetch
python -B "$D/pairs216.py" "$STUDY_CACHE" fetch
python -B "$D/rtc216.py" "$STUDY_CACHE" fetch
python -B "$D/state216.py" "$STUDY_CACHE" fetch
python -B "$D/history216.py" "$STUDY_CACHE" fetch
python -B "$D/statelag216.py" "$STUDY_CACHE" fetch
python -B "$D/tiger216.py" "$STUDY_CACHE" fetch
python -B "$D/local216.py" "$STUDY_CACHE" fetch
```

For the source survey, the only extra dependencies are [laspy
2.6.1](https://pypi.org/project/laspy/2.6.1/) and [lazrs
0.7.0](https://pypi.org/project/lazrs/0.7.0/). The [metadata
selector](wheels216.py) accepts published, compatible wheels only.
The [reader](readers216.py) requires the SHA-256 values below and checks
extracted files against their wheel contents. It neither builds code nor
installs packages globally. Use a fresh isolated cache for these commands.

```text
laspy  44c4d3c38fcef81cdb9201a0b98e5e4f09831c98d2ec1335b9ee59da16a37349
lazrs  43b2e49908e1781f3c3ace7456412e7656aa0a66c15c916423a102a594369000
```

```sh
python -B "$D/wheels216.py" "$STUDY_CACHE" fetch
python -B "$D/readers216.py" "$STUDY_CACHE" fetch
python -B "$D/lengths216.py" "$STUDY_CACHE" "$EARLIER_ROOT"
python -B "$D/revision216.py" "$STUDY_CACHE" "$EARLIER_ROOT" fetch
python -B "$D/flight216.py" "$STUDY_CACHE" "$EARLIER_ROOT" fetch
```

The initial six-tile request rejected sizes inconsistent with catalogue
entries. The documented workflow skips that failed download and uses
only the three pinned source tiles. The separate gauge request is restricted
to the confirmed flight date and the immediate following midnight.
