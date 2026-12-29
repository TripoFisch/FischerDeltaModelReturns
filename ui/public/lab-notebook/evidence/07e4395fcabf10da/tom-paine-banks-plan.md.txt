# Does independent bank topography bound the missing area in Tom Paine?

December 29, 2026 after the [survey-only decision](tom-paine-section-plan.md).
At 2 ft the archival area exceeds measured area at all four common
locations in reach 185. At least one bank was missing at 3 ft at every
one, preventing any broad geometry conclusion. The independent heights needed for a
check have not been requested. No new water or salt simulation, protected
time series or parameter changes.

## Independent registered windows

Repeat the 100 m source windows and sites in [the survey selection](tp-depth-sampling.md).
Use [DWR's static 2025 bare-earth product](https://publish.data.ca.gov/dataset/2025-san-francisco-bay-delta-lidar)
([Zone 3](https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone3_Hydroflattened_2025_LIDAR/ImageServer),
published December 2026). The grid is one US survey foot, EPSG:6420,
NAVD88, with Geoid 18. Download a 512 by 512 native nearest-neighbor
sample around each registered point including the gauge. Verify signatures
and metadata. The survey points use EPSG:26910 horizontally and NAVD88
in survey feet. Carry transformation uncertainty in comparisons.
Treat the terrestrial product strictly as an estimate of bank heights.
It has been hydroflattened, so it cannot yield bed depths below the water.

Use the previously accepted sounding bands and same projected normals.
Repeat using the less detailed model line. At each normal, identify a
constant level over at least 10 contiguous horizontal feet within a
±20 ft search of the channel axis. Allow no more than 0.01 ft variation.
The lowest qualifying run must include the low bed in its span or
be within 10 ft of it. Require both shores tied to the same horizontal
reference. Stop on an apparent bridge, unresolved second channel, or
an interruption below the candidate water level by more than 0.10 ft.
For each side use the first rise of at least 0.1 ft above that plane
persistent for three consecutive feet. Also test the median at offsets
of ±3 ft along-channel. Reject a bank lower than the observed endpoint
by over 0.5 ft. Any height below the water plane is unavailable from
this terrain. Do not blend older bed and newer bank positions without
bounds.

## Test and alternatives

For each 3 ft or 5 ft target, require a rise to that height on each
side within 50 m. If the measured endpoints do not reach it, retain
their area and enclose the unresolved strip between vertical walls
at each endpoint and a 0-depth-slope extension to the first persistent
bank at that level. The upper area assigns the full missing width the
nearest endpoint elevation. Show sensitivity to a ±2 m registration
shift horizontally, ±0.1 ft in the soundings and ±0.3 ft in the terrain.
Allow interpolation only over the exposed part of an independently
resolved bank. Where the flattened plane covers the target, report
the low-stage evidence alone. As a separate geometric bound ignoring
shore shape, integrate the survey up to the endpoints and use the first
persistent rise above 5 ft for the outer limits. A conservative bound is
not a surveyed profile. The bank inference assumes monotone connection,
without a submerged second trough or abrupt intervening changes.

Repeat the earlier rule of at least three distinct 185 locations with
common native and simplified support agreeing above 10% at 2 and 3 ft,
even under uncertainty. Count independent sites by location, not band
or axis. Count the gauge separately and do not count it toward three.
Report unmatched coverage, absent bank observations, obstruction and
projection sensitivity. Passing this more permissive bound would justify
only a separate prospective sensitivity study. Failure precludes a reach-wide
revision and is not evidence of matching geometry.
