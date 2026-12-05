# Independently forced Natomas Cross Canal rainfall

This experiment asks how much new November water is supported by actual basin
rainfall before assigning the unexplained Sacramento budget to a tributary.
It uses no Verona discharge, residual-derived inflow, fitted runoff coefficient
or parameter selected from outcomes. It does not generate an outlet hydrograph.

The [plan](plan.json) and [freeze receipt](freeze.json) were recorded after
geometry/metadata inspection but before basin rainfall or runoff outcomes.
The November river deficits were already known. This is therefore a prespecified
attribution diagnostic on reused events, not untouched forecast validation.

## Actual drainage geometry and external loss parameters

The primary [DWR CVHS Natomas Pleasant Grove layer](https://ferix.water.ca.gov/arcgis/rest/services/ferix/cvhs/MapServer/18)
supplies 26 actual subbasin polygons, names and historical hydrology parameters.
Their union is **812.403 km² (313.671 square miles)** in California Albers
equal-area coordinates. This differs from the approximately 292 square miles
in the [1993 Placer Cross Canal plan](https://www.placer.ca.gov/DocumentCenter/View/1253/Cross-Canal-Watershed-Flood-Control-Plan-Volume1-Archived-PDF?bidId=).
The older report describes the canalized Coon/Markham/Auburn/King and Pleasant
Grove/Curry drainage connections. The experiment uses the actual DWR polygon
domain and retains this vintage/delineation difference; it does not scale an
arbitrary bounding box or force the older area.

Fifteen supplied polygons need self-touching geometry repair. Each repair changes
area by less than 1.5e-14 fraction; the union overlap fraction is 2.68e-11.
Holes and all repaired components remain included. Material area or overlap
changes fail the preparation. Native `Shape_Area` values are not interpreted
from the service coordinate-unit label: areas are recomputed from geometry.

The layer metadata identifies initial loss in inches, constant loss in inches/hour,
and impervious percentage. All initial losses are 0.74 inches (18.796 mm).
Coon/Markham constant loss is 0.01 inches/hour (0.254 mm/hour); other subbasins
use 0.05 inches/hour (1.27 mm/hour). Every individual value and area remains in
prepared inputs. These historical model parameters are external constraints,
not measured current soil conductivity or locally validated runoff coefficients.
Historical impervious fraction is interpreted in the published loss-model role;
it is not a newly mapped current directly connected impervious layer.

The transform field is **User-Specified S-Graph**. Its ordinates and complete
current channel routing were not obtained. No substitute triangle or fitted lag
is presented as an exact CVHS reproduction. The experiment estimates generated
excess volume, not arrival, recession, outlet storage or Verona skill.

The separate Wadsworth layer covers much more than the independently documented
58-square-mile Wadsworth analysis-point drainage, includes upstream Butte/Sutter
areas, and contains zero-valued parameter placeholders. Its whole area is not
added as a new source below measured BSL. That would risk counting upstream water
twice. Independently delineating downstream Sutter drainage remains open. A
USGS NLDI basin snapped near the Wadsworth analysis point returned only 21.61 km²,
far below that documented 58-square-mile drainage; it is rejected as a complete
managed-basin substitute rather than silently accepted from a successful API call.

The lower NCC also needs a two-way hydraulic connection. The [2024 Water Board
enhancement permit](https://www.waterboards.ca.gov/centralvalley/board_decisions/adopted_orders/401_wqcerts/5a51cr00132.pdf#page=3)
describes a nearly flat reach controlled mainly by Sacramento backwater and
proposes lowering islands to create seasonally inundated juvenile fish habitat.
This establishes a relevant storage/backwater mechanism, not 2026 as-built
geometry or a measured storage-volume curve. Rainfall-generated excess cannot
simply be added to Sacramento flow with an assumed one-way outlet.

## Rainfall, losses and comparisons

Stage IV uses native noon-to-noon daily totals; the [NOAA product specification](https://api.water.noaa.gov/about/precipitation-data-access)
defines the accumulation clock. Revised NetCDF files commonly set scalar `time`
to midnight of the date, but the archived December 3 file instead contains a
within-date scalar timestamp. The global `data_time` records the actual 12Z
endpoint. The exact endpoint, one-day filename/date, scalar units and scalar
calendar date are checked; the scalar is never used as the accumulation end.
Raw clocks and `creation_time` are preserved to expose revisions. Inches
convert to millimetres by exactly 25.4. MRMS uses the existing archived
MultiSensor QPE one-hour Pass 2 product, with each GRIB identity, native grid,
timestamp and source digest checked.

Each native precipitation cell is intersected with each actual subbasin in
equal-area coordinates. Grid edges are densified before reprojection; doubling
the edge resolution must change overlap weights by less than 1e-4 of each
subbasin area. Stage IV's 75 intersecting cells give a maximum partition error
of 8.4e-15 and refinement L1 difference of 1.68e-5. Missing data in any cell
contributing positive area make that subbasin interval unavailable. Observed
partial volume remains explicit; it is never inflated into complete basin rain.

For November 17/20 08Z through December 1 08Z, native daily rainfall provides
minimum and maximum allocation bounds: an edge day's rain could all fall inside
or outside the partial day. Uniform within-day allocation is separately labeled.
These are bounds on **new rain falling in the nominal whole window**, not bounds
on outlet discharge or the gapped covered river ledger. Preexisting storage and
imported water can supply additional discharge. A generous rain-supply comparison
can rule out a source being sufficient; it cannot identify the remaining source.

The [HEC initial-and-constant event formulation](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/canopy-surface-infiltration-and-runoff-volume/infiltration/initial-and-constant-loss-model)
motivates two unchanged-parameter cases: the published initial loss and zero
initial loss. Within each constant-intensity interval, the implementation splits
the exact time at which initial loss fills, then applies constant infiltration
for the remaining time. Impervious rain bypasses these losses. All rain is
accounted as excess, initial loss or constant loss. This is a transparent
continuous-time interpretation, not a claim of byte-identical HEC-HMS output.

For Stage IV only, a third case carries initial-loss depletion from the declared
antecedent rainfall without recovery. **Initial-and-constant has no ET or drying
recovery and is an event model.** That case is an antecedent-memory sensitivity,
not simulated continuous soil moisture or a measured stored-water release.

The existing November 18–23 and November 29–December 3 MRMS windows compare native
hourly rain against exactly the same daily totals spread uniformly, and against
uniform Stage IV. All loss parameters remain fixed. This isolates how hourly
intensity changes generated excess while retaining the separate rainfall-product
difference. Missing forcing prevents an event score. No case is promoted.

## Reproduce in an isolated research environment

Install [requirements](requirements.txt) in a research environment, not the
production runner. Public source geometry and metadata must match the frozen
hashes. The small [source archive](sources.tar.gz) preserves those exact bytes
and retrieval receipts. Existing Stage IV and MRMS national raw archives are
reused; absent daily files may be acquired with `fetch_stage.py`.

```sh
python tools/validation/lateral_runoff/fetch_stage.py STAGE_IV_CACHE
python tools/validation/lateral_runoff/prepare.py \
  --geometry SOURCE/cvhs-18-features.geojson --metadata SOURCE/cvhs-18.json \
  --stage-iv STAGE_IV_CACHE --mrms MRMS_CACHE --output NEW_PREPARED.json
python tools/validation/lateral_runoff/run.py NEW_PREPARED.json NEW_RESULTS.json
python -m pytest python/tests/test_lateral_runoff.py -q
```

One CPU and 8 GiB are sufficient; reserve weather capacity separately. Preparation
may take several minutes to decode 216 national hourly grids; actual runtime is
recorded by the coordinator. Prepared inputs preserve raw-source hashes, clocks,
coverage, subbasin areas/parameters and code hashes. Existing output paths are
rejected. Tests check analytic losses, time subdivision, intensity sensitivity,
holes/fractional cells, partial-day bounds, missing rain and water conservation.

## Actual results, December 4, 2026

**Hourly storm intensity materially changes generated runoff under exactly the
same historical soil/loss parameters. New rain during the later November
transfer window cannot alone supply the remaining river deficit under this
precipitation product and delineation.** These are physical attribution findings,
not demonstrated prediction improvements.

All 26 Stage IV days and 216 MRMS hours had complete positive-area rain coverage.
The 968 intersecting MRMS cells passed partition/refinement checks (maximum
relative partition error 6.2e-15, refinement L1 fraction 5.0e-7). The original
[compute result](results/20261204-results.json) retains every declared case;
[compressed inputs](results/prepared.json.gz) support offline reproduction.

Volumes below are million m³ of rain or generated excess, **not outlet discharge**.

| Window | Rain product / temporal treatment | Rain | Published initial-loss excess | Zero-initial-loss excess |
|---|---|---:|---:|---:|
| November 18–23 | MRMS native hourly | 52.447 | 24.854 | 36.075 |
| November 18–23 | Same MRMS totals, daily spread | 52.447 | 15.269 | 22.992 |
| November 18–23 | Stage IV daily spread | 52.316 | 17.024 | 24.977 |
| November 29–December 3 | MRMS native hourly | 13.455 | 0.796 | 6.784 |
| November 29–December 3 | Same MRMS totals, daily spread | 13.455 | 0.667 | 4.022 |
| November 29–December 3 | Stage IV daily spread | 12.225 | 0.754 | 3.761 |

For the main storm, hourly intensity increases excess **62.8%** in the published
initial-loss case and **56.9%** in the zero-initial-loss case, while the rain total
is unchanged. Stage IV and MRMS whole-storm totals differ by only about 0.25%,
so this intensity effect is not explained by simply adding more rain. The later
event also changes: +19.3% and +68.7% respectively. Daily spreading supplies more
time for constant infiltration and can materially suppress modeled storm runoff.
Neither result establishes that the historical loss parameters or resulting
excess are correct against measured canal flow; no independent current outlet
hydrograph was obtained.

| Nominal river-budget window | New-rain minimum–maximum allocation | Uniformly allocated rain | Published / zero initial-loss excess under daily spreading |
|---|---:|---:|---:|
| November 17 08Z–December 1 08Z | 63.139–66.888 | 64.732 | 21.028 / 28.751 |
| November 20 08Z–December 1 08Z | 14.221–30.502 | 17.903 | 1.875 / 4.871 |

The [earlier measured-boundary ledger](../river_budget_attribution/README.md)
still lacks 61.588 million m³ over 246 covered hours in the transfer window.
Even assigning **all** 30.502 million m³ of possible same-window new NCC rain to
those covered hours leaves 31.086 million m³ from other sources, prior storage,
measurement error or an incorrect boundary description. This deliberately gives
rainfall the whole nominal window and 100% runoff: it is a generous supply
screen, **not an equal-mask budget correction**. QPE and delineation error also
remain outside these allocation bounds. Full November's 66.310 million m³
covered deficit is almost as large as the 66.888 million m³ all-rain ceiling;
the external loss cases generate only 21–29 million m³ under daily spreading.

Antecedent NCC rain from November 7 12Z to November 20 08Z is substantial:
78.276–93.106 million m³ by the same allocation bounds (90.634 under uniform
spreading). This makes delayed storage/return physically worth investigating,
but is **not a measurement of water still stored or available for release**.
The no-recovery initial-loss diagnostic reaches the wet case in both budget
windows. It contains no drying, ET or measured soil state and cannot determine
real antecedent saturation.

**Decision:** retain native hourly precipitation as a material runoff-process
input and pursue independently measured canal/backwater storage and managed
transfers. Keep the old model and these research cases separate until outlet
observations demonstrate skill. There is no forecast score, production change,
new selected coefficient or claim that rainfall closes the Sacramento budget.

Nine focused tests passed locally and on compute. Per-step event water closure
was within 1.78e-15 mm. The successful batch used **60.74 CPU seconds, 309.8 MiB
peak memory and about 61 seconds wall time**, under the one-CPU/8-GiB/20-minute
limits. The normal research worker was restored and the weather timer remained
active. The [receipt](results/receipt.json) preserves package versions, source
and output hashes, timing, tests and the failed-attempt records. Full result
SHA256: `2cb04f43ca30af513b3fbc60cf0e986c758463909c532179c480306931ce3257`.

Two failed attempts are retained. The first stopped before preparation because
the compute image lacked `/usr/bin/time`; the wrapper now uses shell timing.
The second correctly stopped at the overly strict midnight-scalar assumption
on December 3. The [correction receipt](clock-correction.json) records independent
review and a new source snapshot before any rainfall outcome was inspected.
Wrong accumulation end, calendar date and units still fail; no scientific case,
date window or loss parameter changed.
