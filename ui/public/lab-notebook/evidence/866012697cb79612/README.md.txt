# How much of a narrow flood channel is visible from above?

We tested water along Tule Canal and its floodplain near Woodland.
The question for New Hope is whether separating the channel, its banks
and the floodplain will help place the shoreline outside the original
study area. We kept the old geometry intact. We tested new ideas on
historical inputs and retained the current model settings.

**The finer shoreline reduced total mistakes but missed more water.**
We froze the sensor choices, training code and comparison methods in a
[dated record](lock.json) before reading the later images. Of 15
selected satellite dates in 2020 through 2023, 13 had enough paired
observations. Eight had ordinary flows, three had moderate flows and
two had broad floods. Other instruments had already observed parts of
these winters. We use the new images to test transfer under a measured
stage, without claiming independent flood events or forecast accuracy.

| Clear ten-metre samples | Method | False wet among dry | Missed among wet | Errors |
| --- | --- | ---: | ---: | ---: |
| Reach, 365,752 | Previous connected shoreline | 7.89% | 17.02% | 38,057 |
| Reach, 365,752 | Finer shoreline | 6.31% | 18.35% | 35,223 |
| Lower channel corridor, 10,323 | Previous connected shoreline | 6.57% | 10.73% | 789 |
| Lower channel corridor, 10,323 | Finer shoreline | 4.53% | 11.41% | 651 |

The [comparison](transfer.json) counts errors using green and near
infrared reflectance. In the reach, the error count fell 7.45% and
water overlap rose from 68.75% to 70.04%. A second test using shortwave
infrared saved 584 errors but lost 23 after removing the strongest date.
Its water overlap fell. Even if only cells with differing optical labels
are uncertain, the first gain could be anywhere from 48 extra errors
to 3,438 fewer. The [bounds](bounds.json) examine worst cases,
without assuming each label is correct or equally likely to be wrong.

The [candidate](borrow.py) learns where rising water first becomes
visible on the earlier images. It charges half a misclassification for
each shared side where wet meets dry and one vote for disagreeing with
the earlier 30 m contact prediction. A minimum cut balances those costs
with the actual water and dry observations. Unseen cells continue to
use the older method. The older optical prediction only influences
visibility. These thresholds cannot serve as a channel bottom, volume
or gate setting.

## What was measured

A water-level measurement tells us when to look for a flooded bank.
An optical sensor records reflected light from the top of the scene.
A field survey measures a cross section of flowing water. Those are
three different measurements.

Our [geographic controls](geometry.json) use the named Tule Canal
polygon and the six connectivity tests from the [previous Woodland
study](../hope216_moderate_20261230/README.md). The registered USGS
location is 23.2 m from the nearest mapped line. The model head
lies on that line 28.6 m from the gauge. The registered centerline
tracks the public line to within 0.05 m at 101 test points in the
lower 993 m. The optical window contains another kilometre of canal
upstream. A nearly perfect line does not prove a correct width.

The [wiring audit](wiring.json) found a single discharge input here.
The Woodland release measures the total upstream, including Fremont
Weir spill and Cache Creek. A new source at that location could count
the same water twice. The documented Sacramento Weir contribution joins
farther downstream. The discharge port and parcel handoffs are distinct.
The checked local static features did not provide gate schedules. No
operating state was inferred and no control structure was added.

The area for the [comparison](placement.json) contains 30,640 ten-metre
cells, including 989 within 100 m of the canal downstream of the stored
model head. Of those, 86 lie by the first 100 m of modeled line. The
ground and Sentinel-2 grids have a 5 m phase difference in both axes.
We kept only cells fully covered by the stable reach under this shift.
The full 58,903-cell overlap remains a separate diagnostic. An observed
sample means one usable cell on one day. The same surface can occur on
many days, so the nominal sample count is not a count of independent
experiments.

### Inputs

* Contains modified Copernicus Sentinel data from 2017 to 2023, retrieved
  through [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a).
  The [catalogue](inventory.json) covers tile 10SFH, relative orbit
  113, January through May. Count one acquisition per day using the
  latest processing time where products overlap. Selection uses tile
  cloud metadata and the state station. Neither local visibility nor
  local water labels enter the choice.
* The [date receipt](dates.json) carries source times and digests.
  Collection-level sensor coverage spanned 215 entries and 182
  distinct dates. Reject tiles at 55% cloud or higher. Omit later dates
  already scored with Landsat. The 99 candidate times left three
  without complete station pairs and eight with no verified additive
  correction in the version 04.00 example. The event groups were
  capped at eight low, eight moderate and four broad cases in each
  era. The [timing check](timing.json) compares tile sensing time
  with the satellite pass start and an alternate local clock.
* [California YBY](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=YBY)
  sensors 1 and 20 supply event-mode stage in feet and computed flow
  in cubic feet per second. Both measurements must have clean readings
  at most 30 minutes on either side. The vertical zero is conditional
  at -0.470 m NAVD88. Use UTC minus eight for the primary brackets and
  seasonal Pacific time for a sensitivity. The two clocks did not
  change a selected flow group. Low flow is below 50 cubic metres per
  second. Moderate means 50 to 500 and broad means above 500. The
  historical high-flow check above 100 overlaps the moderate and
  broad groups.
* Verify individual [spectral products](support.py) against the
  calibrated processing example. For revisions below four, divide
  digital numbers by 10,000. For the checked later products, subtract
  the documented common offset of 1,000 first. All three bands have
  the same scale. A common additive adjustment does not change whether
  green is larger than infrared. It can change which samples qualify
  as physically meaningful reflectance.
* [Optical scoring](pixels.py) uses Sentinel-2 B03 above B08 as the
  primary indicator and B03 above B11 separately. The scene class
  provides another coarse test. The two 20 m sources are repeated on
  their four contained 10 m cells, not treated as four independent
  measurements. The paired mask requires scene classes 4 through 6,
  positive radiometric denominators, valid reflectance between zero
  and one and at least 65% support over the registered footprint.
  The [additional red-band test](obscuration.json) uses B04 only on
  earlier ordinary dates. Missing support is reported separately.
* [Field measurements](../delta_flood_onset_20261230/README.md)
  supply single-channel visits, signed offsets and quality flags.
  The [older section comparison](../hope216_moderate_20261230/section.json)
  identifies which readings were combined within a visit.
  [Terrain and imagery](../hope216_margin_20261230/README.md) and
  the [old radar receipt](../hope216_margin_20261230/pairs.json)
  supply the other independent source checks. No additional federal
  continuous observation requests were made.

### Reading the results

Most pixel records contain four integers in order. They count clear
samples, observed water, false wet predictions and missed wet predictions.
The [score routine](measure.py) divides false water by all observed dry
samples and misses by all observed water. Precision is the share of wet
predictions that were actually wet. Intersection over union counts
confirmed wet cells divided by every cell considered wet by the sensor
or the model. Missing denominators stay undefined. The synthetic test
covers all 512 clear subsets of nine cells.

The coarse comparison aggregates complete three-by-three groups on the
Sentinel-2 lattice. It tests sensitivity to measurement scale and does
not use another acquisition. Spatial shifts are stress cases. The
[stored geometry](channel_grid.py) integrates width over 25 subpoints
within each pixel without fitting a horizontal offset.

### Where we checked against the river

In the [width test](hydraulics.json), the released power law was
refitted to 27 earlier visits near the gauge. On the next 24 visits
the mean absolute width error was 3.705 m. Fixed-gradient, depth-aware
conveyance produced a larger error of 14.29 m. Adding measured stage
reduced the width error to 3.48 m but changes the information supplied
to the model. Nearly equal measured levels coincided with flow ratios
above two. The [backwater alternatives](backwater.json) and
[bounded rating](joins.json) did not clear all the location and quality
checks. Only one of the 24 later near-gauge visits was rated fair or
better.

One [survey](coincidences.json) on 14 April 2023 measured a width of
53.04 m. A satellite passed 1.95 hours later, within 2.14 cm of that
level. The map spans 48.07 m here. Only 13.75 m of the measured width
was observable at the estimated section. Moving the position by ten
metres could change the answer. We retained the failed support check.
[Earlier low flows](obscuration.json) offer little help. Only 342 of
1,148 samples in the mapped channel were usable and 290 had a
vegetation index above 0.3. There were too few [paired radar
dates](radar.json) on any one track for an independent comparison.

### Why simply draining more slowly failed

We examined the already opened dates again after the transfer test.
These checks are exploratory.

1. Keeping every earlier visible patch for up to 30 days during
   recession [added 19,209 errors](retention.json) on the later
   reach. Restricting retention to mapped marsh added 9,536. A
   four-face pass test on the original one-metre lidar aggregated
   to ten metres left too few trapped low points to change a label.
2. On 13 February 2023, all 7,402 missed wet samples stood over
   0.5 m above the measured level even using the lowest surveyed
   sample within each pixel. The [spatial check](footprint.json)
   identified a straight 370 m edge where water abutted clear dry
   cells. Many of these pixels share the 3.89 m elevation that the
   [source investigation](../hope216_margin_20261230/README.md)
   found instead of usable ground. A straight edge alone does not
   establish water management.
3. [Station history](duration.json) places the last recorded level
   above 3.89 m about 311 hours before that image. On 24 May 2023
   it had been about 290 hours. The same mechanism cannot explain
   every field. On 15 May 2018 the previous 28 days peaked at only
   3.12 m. Coverage requires clean samples in at least 95% of the
   hours, no gap longer than three hours and no window beginning
   before January of that year. Duration sums the trapezoids of a
   binary indicator without extrapolation. Gaps can hide short peaks.
4. A [storage test](pocket.json) allowed unresolved pockets to
   retain a fraction of the prior flood. We kept the channel corridor
   and all existing water calls. We made no changes on unsupported
   dates. If pocket depths are spread uniformly from zero to D, a
   filled fraction x holds D times x squared divided by two per unit
   area. Measured overtopping supplies increases. Below the sill
   the stored volume either drains instantly, remains impounded, falls
   exponentially, or loses water in proportion to the square root of
   volume. The 7, 14 and 28 day scales and D of 0.12 and 0.50 m are
   sensitivity limits, without measured outlet coefficients. Every
   path balances supply, remaining storage and drainage separately.

Holding all water at D of 0.12 m raised the later error count from
35,223 to 68,264. With a 14-day square-root loss the mean squared
error on fractional water improved from 0.09630 to 0.09328, but only
two later dates changed and binary totals were identical. The same
calculation on earlier dates increased mean squared error from 0.03907
to 0.14577. Changing storage alone would flood too much dry land.

A useful next measurement would pair surveyed dry-season ground
and drain directions with field water levels during recession. Look
inside and outside the long straight boundary first. Gauge error,
unresolved ponding, managed water, localized inflow and sensor effects
remain possible. No discharge or operating rule follows from these
images.

## Reproduce the checks

Use the Linux Python 3.13.5 interpreter, local 2.1.5 Python modules
and dependencies of the [earlier section study](../hope216_moderate_20261230/README.md).
Set STUDY_CACHE, EARLIER_ROOT and MODERATE_CACHE as in that study.
The pinned versions include Shapely 2.2.0 and GEOS 3.14.1. Include the
repository Python packages and the matching local native module on
the Python import path. CHANNEL_CACHE is a separate private directory
outside the source tree with the retained public records for this study.

```sh
D=tools/validation/hope216_channels_20261230
python -B "$D/verify216.py" "$STUDY_CACHE" "$EARLIER_ROOT" "$MODERATE_CACHE" "$CHANNEL_CACHE"
```

Keep Python assertions enabled and the network disabled. The
[checks](checks.json) pin local methods and results as well as earlier
studies. The [verifier](verify216.py) replays 23 steps and checks the
immutable transfer lock. Keep the original float, image and source
versions. A revised source needs a fresh experiment.

### Source order

For authorized public retrieval only, the original order was as below.
Retain the earlier caches, run each step separately and stop on provider
errors, throttling or changed bytes. Imagery reads are bounded public
tile windows. No temporary asset links belong in a saved receipt.

```sh
run_channel() {
    file="$1"
    shift
    python -B "$D/$file.py" "$STUDY_CACHE" "$EARLIER_ROOT" "$MODERATE_CACHE" "$CHANNEL_CACHE" "$@"
}
run_channel inventory fetch
run_channel inventory
run_channel metadata fetch
run_channel dates fetch
run_channel support
run_channel pixels fetch
run_channel pixels
run_channel red fetch
run_channel transfer freeze
run_channel pixels fetch later
run_channel pixels later
run_channel history fetch
```

The retained [locked files](lock.json) must already be present and
verified before revisiting the later imagery. The command above checks
the old lock. A fresh acquisition cannot recreate the original
registration time. The stage history uses the public California YBY
station on the same open dates. Its 23 windows contain 51,885 clean
readings. The last interval stops before any outcome after the overpass
can contribute to the calculation. No raw observations, imagery or
credentials are distributed with the tests.
