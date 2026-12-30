# Where does the wet edge by Woodland come from?

The water visible on 13 February 2023 stopped at a long, straight
field boundary. The agricultural boundary is real. We could not verify
a drainage route, an open gate or a measured water transfer there.
Assuming every field flooded or every pond drained gave poor results.

## How well did we place water?

The [previous shoreline](../hope216_channels_20261230/README.md)
missed most of the water visible in these mostly dry scenes.
We tested a small extension that lets some fields retain water after
the river falls. Of 24 previously unused dates between January and May
in 2020 through 2023, 23 had enough clear coverage. The
[comparison](transfer.json) uses 639,357 paired ten-metre observations
on 30,640 cells. Several dates cover the same water. Count each date,
not each cell, when judging how often a method helped.

| Water indicator and method | Dry marked wet | Water missed | Total errors |
| --- | ---: | ---: | ---: |
| Near infrared, previous shoreline | 219 | 20,287 | 20,506 |
| Near infrared, field retention | 3,314 | 13,136 | 16,450 |
| Shortwave infrared, previous shoreline | 293 | 29,433 | 29,726 |
| Shortwave infrared, field retention | 1,387 | 20,281 | 21,668 |

**Keep the current model.** Field retention recovered 7,151 missed
samples in near infrared but added 3,095 false wet. It changed only
four of the 23 dates, with most of the gain on 8 February 2023. Even
after removing that day it saved 933 errors. The near-infrared share of
dry land mistakenly shown wet rose from 0.035% to 0.536%. The share of
visible water missed fell from 97.89% to 63.39%, still much too high.
If only the clearest joint optical labels count, missed water fell
from 10,950 to 5,370 while false wet rose from 79 to 638.

Beyond the selected fields and the main channel, the near-infrared
count fell from 9,094 to 7,431. This smaller gain matters because the
original line already informed the study. Each method used measured
river conditions. These are conditional shoreline checks. They cannot
measure forecast skill or a competitor's error.

## The evidence for a physical division

* We kept the [line](frame.json) from the largest missed patch.
  A longer edge appears on a different patch. Its existence does
  not justify moving the chosen line. The southern side has only
  40 m of optical image available.
* Across four [state land-use maps](land.json), the 370 m line lies
  on average 1.05 m from a field division. Every offset control at
  least 40 m away fits worse. On three [aerial surveys](aerial.json)
  the center strip was brighter and had a lower vegetation index.
  The ten-metre strip cleared both checks in 2018 and 2022.
* A [county waterway](controls.json) runs nearly parallel. Even
  combining this map with federal drainage lines gives
  [no path](path.json) to Tule Canal through gaps up to ten metres.
  A 30 m search would bridge five gaps, including one of 27.16 m.
  The [aerial controls](junction.json) failed to confirm any of
  those gaps in two years. Subsurface structures could be invisible.
* [Ground survey coverage](survey.json) did not yield a second
  dry-ground acquisition over this line. [Radar](radar.json)
  gave mixed signs across both sides. No pass supported the
  original 24-hour requirement. Exact gate operation and the
  presence of standing water on the mapped shelf remain open.
* [Other field divisions](contrast.json) did not consistently show
  the same break. Among earlier ordinary-flow dates supported by
  crop mapping, many [missed samples](rice.json) fell in former
  rice checks. Assigning all those fields wet quadrupled errors.

## Calculations

The [water ledger](fieldstore.py) tracks volume per potential square
metre. For a uniform distribution of unresolved depths from zero to D,
a fraction x covered by water stores D times x squared divided by two.
We tested D of 0.12 m as the primary and 0.50 m separately. Neither is
a surveyed check height. Water enters as measured rain per unit area or
as the additional depth required to reach a measured daily maximum head.
Only the deficit can be filled. Surface loss shrinks the wet area.
We account for overflow and do not return these diagnostic amounts to
the modeled river. A future connected calculation must debit the river
once and record the actual outlet.

Use the previous 28 complete local calendar dates with no carry
across January 1. Missing observations restart dry and full bounds.
A known complete overbank fill can resolve both bounds. Subsequent
days need measured demand and rain for the primary method. A missing
measurement never becomes a reported zero. A resolved store can also
result from rain or drying alone. The [balance](balance.json)
records the supported span, limits and budget. An extra comparison
requires high stage within the window. It changes only fractional scores.

The [field masks](field_model.py) apply uncertain retention only on
the conditional 3.89 m shelf,
outside the main canal corridor, where at least two **earlier**
mapped crop years show rice. Current stage must be below 3.89 m.
Keep pre-existing water everywhere. If the bounds disagree or a
land record is unavailable, retain the reference. The wider policies
test holding water, drainage by gravity, a linear store, direct pan
evaporation, temperature-derived evaporation, and the statewide
planting signal. [Spatial alternatives](spatial.json) preserve
integrated area and equivalent water volume while changing the
order in which a contiguous field fills. No universal order won.

The [first comparison](policy.json) used only the previous 26 images.
The [lock](lock.json) preserved the plans, control methods and
[per-date mask digests](masks.json) before retrieving the selected
windows. We rebuilt those masks without target labels and verified
the digests before scoring. The [paired coverage](support.json) retains
the failed 10 January 2020 attempt. All [target dates](targets.json)
are low discharge under 50 cubic metres per second. One internal script
description uses moderate in the ordinary-language sense. None of these
dates is in the earlier 50 to 500 cubic metres per second class.

For each spectral test the table uses wet above 0.5 and dry otherwise.
The fractional score is the mean squared difference from a binary
water indicator. The data files also report averages that weight
each day equally, both error rates and the gain after dropping the
best day. The requirements in the result apply to each candidate separately.
At least eight dates across two years and high-stage opportunity in
two separate years were required. Lower binary and squared errors on
both indicators must survive removing the best day. Neither error type
may increase. The earlier years must avoid deterioration and the
area outside the chosen fields must improve. High stage never proves
an inlet actually opened. No method passed all checks.

## Does an earlier image help?

While the new windows were arriving and before scoring any of them,
we [sealed](sequence.json) a separate test. Pick the latest usable
image from two to 28 days earlier in the same year, excluding the
current image. For both reflectance indicators and a strict common
label, [the pairs](pairs.json) distinguish water staying wet, draining,
newly appearing and remaining dry. All pair summaries refer to visible
water only. Omit groups with fewer than 50 matched cells.

In the January to February 2023 recession, 1,179 of 1,181 previously
wet repeated-rice samples outside the chosen fields stayed visibly wet.
Most of the other shelf water disappeared. The May recession was
different. In the same class, 345 previously dry cells became wet.
A planting pulse, different management or a change in surface appearance
could produce that reversal.

[Requiring strictly visible earlier water](memory.json) before adding
the pan fraction recovered 3,551 missed samples while adding only 11
false wet. All the improvement came from one February date. Carrying
the earlier footprint forward without testing land use made thousands
of extra errors. A time-ordered weather-only store also failed on the
new dates. It starts full on the previous wet footprint, applies rain
and loss only on complete intervening days, and has no river input.
There is no measured depth or discharge in an optical wet cell.

## Public sources and limitations

* [California Statewide Crop Mapping](https://data.cnra.ca.gov/dataset/statewide-crop-mapping)
  and the [catalogue audit](atlas.json) document the 2020 through 2023
  boundaries. Service revisions postdate the February event, including
  maps describing earlier crop years. Missing or overlapping classes
  provide no evidence of cultivation. [Route observations](path.json)
  describe the public county and federal sources, dates and geometry.
* [USDA National Agriculture Imagery Program](https://planetarycomputer.microsoft.com/dataset/naip)
  summer images at 0.6 m support only the geometry checks. Contains
  modified Copernicus Sentinel data from 2017 to 2023. The
  [radar dates](radar-days.json) and optical [methods](field_images.py)
  follow the earlier Woodland controls. Tile 10SFH, orbit 113, uses
  surface reflectance B03 above B08 or B11 separately. Scene classes
  4, 5 and 6, positive optical support, documented scale and offset,
  and at least 65% paired coverage are required. Keep 20 m cells
  registered to their four contained 10 m squares. Strict agreement
  requires both comparisons and the scene class to match beyond the
  one-cell mask margin. The two indicators share the green band.
* [California YBY](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=YBY)
  sensor 1 provides the earlier UTC minus eight gauge rule. The
  conditional gauge zero is minus 0.470 m NAVD88. The station cannot
  measure the actual field inlet. [NOAA daily records](weather.json)
  at Davis 2 WSW measured precipitation, pan evaporation and temperature
  18.2 km from the site. We checked against US units and excluded
  flagged observations under the [daily format](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt).
  A [reference estimate](https://www.fao.org/4/x0490e/x0490e07.htm)
  uses FAO-56 equation 52 with solar radiation in water-equivalent
  millimetres. It never fills gaps in the pan measurements.
* [USDA Crop Progress](https://esmis.nal.usda.gov/publication/crop-progress?page=12)
  reports were matched by issue date, always before the overpass.
  The [percentages](planting.json) describe California as a whole.
  Planting minus emergence is a seasonal control. It does not specify
  water use in any particular field.

## Reproduction

Use Linux Python 3.13.5 and the dependencies and private cache arguments
in the [previous guide](../hope216_channels_20261230/README.md),
including Shapely 2.2.0, GEOS 3.14.1 and pypdf 7.2.0. Use a separate
FIELDS_CACHE outside the repository for the new raw public records.
Keep assertions enabled. Run the [verifier](verify216.py) from the
repository root with networking disabled.

```sh
D=tools/validation/hope216_fields_20261230
python -B "$D/verify216.py" "$STUDY_CACHE" "$EARLIER_ROOT" "$MODERATE_CACHE" "$CHANNEL_CACHE" "$FIELDS_CACHE"
```

The [checks](checks.json) pin the earlier studies, plans, programs and
results. If inputs or dependencies change, use a new experiment. The
original source order below documents authorized public acquisition
with the retained metadata and lock. Run each command separately.
Stop on provider errors or changed records. The initial lock and the
separate sequence seal contain the original times and cannot be
recreated by a later download. Keep the checked locks for replay.
The public imagery service uses temporary links that are never saved.

```sh
run_field() {
    name="$1"
    shift
    python -B "$D/$name.py" "$STUDY_CACHE" "$EARLIER_ROOT" "$MODERATE_CACHE" "$CHANNEL_CACHE" "$FIELDS_CACHE" "$@"
}
run_field official fetch
run_field directories fetch
run_field layers fetch
run_field landrecords fetch
run_field airsearch fetch
run_field orthoindex fetch
run_field orthostrips fetch
run_field mappedflows fetch
run_field countylines fetch
run_field radardata fetch
run_field junction_views fetch
run_field field_targets fetch
run_field climate fetch
run_field pans fetch
run_field cropseason fetch
run_field releasetimes fetch
run_field field_lock
run_field field_images fetch
```
