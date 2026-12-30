# When can one gauge describe a shoreline?

A station on the Yolo Bypass near Woodland measures water level. Where
should that water be visible from above? This study asks whether the
[bank calculation tried at New Hope](../hope216_geometry_20261230/README.md)
can recover a gradual transition between a wet canal and a flooded field.
It supplies observed stage at image time. It does not run an issued
forecast, measure transfer through a levee or change the model.

## The wrong river can produce a convincing score

The original 3 km by 1.98 km window includes the Sacramento River. A
[hydrographic check](domain.json) ties its polygon to a separate named
flow line by identifier. The nearest point of the polygon is 1,003 m
from the station. The corresponding polygon for Tule Canal is 6.7 m
away. On 25 low-flow images collected after the method was frozen,
5,208 of the 8,995 Landsat water observations fell in the other river's
mapped area. They cannot establish how the bypass responds to stage.

A map of places wet on most earlier low-flow days [cut the full-window
error](pool.json) from 8,995 to 4,308. Inside the component containing the
station it increased errors from 3,632 to 3,764. A missing main channel
can make an unrelated overlay look like a better flood calculation.

The [station test](isolation.json) failed its location check when a
20 m barrier margin blocked stations shifted by one grid cell. No point
was moved. The separate [reach test](reach.json) uses the independent
Tule Canal identifier. It asks whether at least half that mapped
polygon remains in a single component separated from the Sacramento,
with the true station location checked separately. All six choices
of margin and adjacency retained at least 91.7% of the canal.
Only 3,446 of 6,600 optical pixels had all nine fine cells on this
side under every geometry. The station's nominal point remained in
the component, but the location uncertainty is unresolved.

## What the local test says

These are errors in visible water on that common reach. An error is one
false wet or missed wet 30 m pixel on an image. The connected control
uses terrain and a mapped source. The older switch uses 300 m areas
until flow exceeds 100 cubic metres per second. The candidate uses
[neighboring wet and dry observations](regularity.py) from other years
to infer stage thresholds, then requires contact with a wet channel
along shared cell faces. It changes where water is drawn inside a flat
shelf, leaving the original bank calculation outside it.

| Sample | Clear pixels | Connected | Older switch | Contact candidate |
| --- | ---: | ---: | ---: | ---: |
| 39 earlier images, with each winter omitted in turn | 130,018 | 25,103 | 14,822 | 12,637 |
| Six moderate flows in those images | 20,529 | 5,779 | 5,006 | 4,245 |
| 25 previously unused images from 2020 through 2022 | 86,144 | 3,620 | 3,620 | 3,618 |
| 12 already studied 2023 images | 40,838 | 13,972 | 8,156 | 6,494 |

Fewer total errors come with a tradeoff. In the earlier reach sample,
false water fell from 22,204 to 5,195 pixels but missed water rose from
2,899 to 7,442. Among genuinely dry observations the false-wet rate
fell from 26.4% to 6.2%. The share of water observations missed rose
from 6.3% to 16.2%. In the 2023 sample false water fell from 11,611
to 1,596 and missed water rose from 2,361 to 4,898.

The reach check followed the original test, so it is exploratory. The
[original transfer](verification.json) used the whole window and was
[locked](frozen.json) before the 2020 to 2022 station records or pixel
labels were opened. All 25 usable scenes had flow below 2 cubic metres
per second. **No new moderate-flow test was possible.** In the reach
test the candidate detected 14 of 3,620 water observations and added
12 false wet pixels. Small total errors in dry conditions can hide
nearly complete failure to find water. Compare [water-specific
metrics](wet.json) for both optical rules. Neither a new contour nor
a nominal surveyed canal width resolved these misses.

When [tested as true bed elevations](budget.json), the inferred
thresholds removed 4.60 to 4.80 million cubic metres of high-stage
storage. Mass closure of the conditional solver was better than
0.00001 cubic metres. At the original water budget the implied stage
could be wrong by 1.55 m. A mean-preserving, 12 cm bounded alternative
also changed high-stage storage because saddles changed. The zero-volume
control returns the minimum reachable level as an inversion convention.
The [field check](section.json) separates those 19 dry controls from
the 20 positive-volume cases for stage comparisons. All 19 dry
controls actually have positive measured or operator-estimated flow.

One portable candidate is an [integrated width and area curve](strips.py).
Each horizontal strip becomes active above its bed elevation. Its width
times depth adds to the flowing area. This enforces a width equal to
the derivative of wetted area between crossings. On 24 later near-gauge
visits mean absolute area error fell to 14.07 square metres from 15.33
for a rectangle and 14.78 for separate monotone fits. Width error
rose from 3.24 to 3.48 m against the latter. Only one later near-gauge
visit passed a fair-or-better quality filter. Do not extrapolate the
section along the whole canal. Seek contemporary low-water cross
sections, a surveyed station tie and observations of both wet fields
and channel flow before changing storage.

## Data and interpretation

* The [earlier survey study](../hope216_margin_20261230/README.md)
  describes the gauge, terrain grid, laser flight, project revisions and
  original [station reference](../hope216_margin_20261230/reference.json).
  The [step tests](../hope216_step_20261230/README.md) define the
  3.89 m flat shelf. The earlier
  [field visits](../delta_flood_onset_20261230/README.md),
  [hydrography](../delta_flood_boundary_20261230/README.md),
  [legacy imagery](../delta_flood_lift_20261230/README.md) and
  [terrain and Landsat 7](../delta_flood_drainage_20261230/README.md)
  have their own source receipts. Measurements come from the public
  development windows previously opened for station 11453000.
* Retrieve event-mode river stage and computed flow from
  [California YBY](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=YBY).
  Keep blank quality flags, require both brackets within 30 minutes
  and interpolate to the overpass. Sensors 1 and 20 are in feet and
  cubic feet per second. Convert by 0.3048 and its cube. Add the
  conditional gauge zero of -0.470 m NAVD88 after converting height.
  Use UTC minus eight and repeat with seasonal Pacific time. A computed
  discharge is not an independent current measurement. Relative flow
  errors use at least 10 cubic metres per second in the denominator.
  [Field reference](support.json) and [alternate ratings](rating.json)
  show limits on that interpretation.
* [Landsat Collection 2 Level 2](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2)
  imagery is courtesy of the U.S. Geological Survey. All windows use
  path 044 row 033. Clouds and other bad pixels are omitted before a
  65% clear-scene screen. The primary label is QA water bit 7. An
  alternate label compares green reflectance with shortwave infrared.
  These share a satellite and atmosphere. The [modern](look.py) and
  [legacy](historical.py) readers preserve the sensors' different valid
  bits, scales and visible-band availability. Error counts are paired
  by date and valid pixel. Repeated observations at close locations
  are correlated. Moderate flows span 50 through 500 cubic metres per
  second. The earlier high-flow guard above 100 overlaps that interval.
  Broad floods exceed 500. The actual [2023 comparison](flood.json)
  had three moderate dates and no broad flood.
* Data acquired after registration cover January through May only.
  Old Landsat 5 and 7 scenes come from 1998, 2006 and 2011. Training
  includes these and 2015 through 2019, with only complete pairs.
  During the historical request a date guard rejected May 31 before
  requesting a June boundary. Its exclusion is explicit in the receipt.
  The 2020 to 2022 views were used first for the frozen test. Later
  diagnostics using them must not be treated as fresh confirmations.
  The 2023 cases informed earlier studies. No new federal continuous
  record request was made.
* The [domain audit](domain.py) uses the earlier USGS National
  Hydrography Dataset polygons and flow features. It stopped at a
  self-intersection of the projected Sacramento polygon. The separate
  [topology plan](moderate-topology.md) required an exact match of
  all touched cells and an independent ring test at the gauge before
  intersecting the repaired polygon. Zero local raster cells changed.
  The original source was preserved. A line through a water polygon
  is not evidence of open hydraulic gates or a pipe through a levee.

## Reproduce the tests offline

Use Python 3.13.5 on Linux x86-64 and the pinned package versions in the
[earlier study](../hope216_margin_20261230/checks.json), with Shapely
2.2.0 and GEOS 3.14.1. Keep assertions enabled. Set STUDY_CACHE and
EARLIER_ROOT as in that study. EARLIER_ROOT also needs its earlier
floodlift archive. MODERATE_CACHE is this study's separate private
archive, outside the source tree. It contains the base, extra, test,
older and antecedent station or satellite records as described below.
The scripts compare exact bytes and floating-point receipts. A revised
source or tool version needs a separate study.

```sh
D=tools/validation/hope216_moderate_20261230
python -B "$D/verify216.py" "$STUDY_CACHE" "$EARLIER_ROOT" "$MODERATE_CACHE"
```

The [verifier](verify216.py) checks the [receipt](checks.json), source
dependencies and lock, then replays the registered analyses. Results are
append-only. No raw images, hydrographs, credentials, signed links or
cache contents belong in this directory.

### Original acquisition order

Use the retained private archive whenever possible. Only public authorized
access to the named inputs is supported. Stop on provider errors or
limits. Never retry a restricted endpoint by changing identities.
New source metadata may differ from the locked hashes. The first
lock was made in a fresh tree containing just the declared plans and
earlier receipts, before later gauge requests or image windows.
It is never rewritten by the offline reproducer.

```sh
run_moderate() {
    program="$1"
    shift
    python -B "$D/$program.py" "$STUDY_CACHE" "$EARLIER_ROOT" "$MODERATE_CACHE" "$@"
}
run_moderate archives fetch
run_moderate historical fetch
run_moderate look fetch catalogue
run_moderate look fetch stations
run_moderate look fetch imagery
run_moderate antecedent fetch
run_moderate look fetch catalogue later
run_moderate forward freeze
run_moderate look fetch stations later
run_moderate look fetch imagery later
```

The supporting records in [training](training.json),
[historical](older.json), [extra](extra-sources.json) and
[test](test-sources.json) include source identifiers and hashes. Sensor
data remain in the private archive. Every later question has its own
dated plan and separate notebook decision.
