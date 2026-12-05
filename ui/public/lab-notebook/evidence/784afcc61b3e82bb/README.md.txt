# Sacramento measured-stage storage sensitivity

This experiment asks how much of the simultaneous river budget can be explained
by changes in **mainstem channel storage**, using observed stage and independently
measured widths. It extends the [measured bypass accounting](../river_operations/BYPASS.md).
It does not fit storage to the residual or change live routing.

## Actual comparison

The median-width approximation reduces the upper-reach absolute residual
before the April pulse and in November, but worsens it during the pulse and
later storm. The lower reach worsens in all four windows. **All three declared
width cases give the same direction of change**, so this is not a result of
choosing a favorable width after scoring.

Residuals below are measured inflow minus outflow minus estimated storage change,
in **m³/s averaged over covered intervals**. The upper volume includes the
previous CDR−RCS−FWB boundary terms. New stage requirements retain exactly the
previous common support, and the zero-storage flux results reproduce the prior
budget. There is no new coverage selection behind these changes.

| Window | Covered / total hours | Wilkins–Verona, no storage → median width | Verona–Freeport, no storage → median width |
|---|---:|---:|---:|
| April 5–8, pre-origin | 68.25 / 72 | −35.11 → −24.82 | −0.80 → +3.74 |
| April 8–18, release pulse | 186 / 240 | +8.65 → −12.44 | +8.60 → −13.81 |
| April 20–26, later storm | 123 / 144 | −56.12 → −63.97 | −20.29 → −24.64 |
| November 17–December 1 | 303 / 336 | −78.16 → −71.30 | +2.72 → +4.81 |

November's median upper-channel storage release is **7.48 million m³** on the
303 covered hours. Subtracting that negative storage change reduces the initial
−85.26 million m³ residual to **−77.77 million m³**, an 8.8% reduction in absolute
residual. The combined mainstem release is 9.77 million m³, including the lower
reach. These are covered-interval totals, not complete-event inventory changes.
The p10/p90 assumptions leave upper November means of −71.85/−70.08 m³/s; none
comes close to closure.

During the pulse, the median combined channel storage **gains 29.13 million m³**
on the 186 covered hours, changing the combined residual from +17.25 to −26.25 m³/s.
In the later storm, the same approximation gains 5.40 million m³ on 123 covered
hours, increasing the combined deficit from −76.41 to −88.61 m³/s. Before the pulse,
it releases 3.65 million m³ and reduces the combined deficit from −35.91 to −21.08.
Adding a real storage term can worsen apparent closure when other terms remain
unknown; a small original residual may have reflected cancellation of errors.
These comparisons neither validate the tangent geometry nor justify ignoring
storage to obtain a smaller residual.

All covered event discharge and local-stage ranges lie within the corresponding
historical measurement ranges. That avoids an obvious range extrapolation, but
does not establish reach-wide representativeness, stable historical datums or
connected floodplain storage. **No live storage, geometry or routing change is
promoted.** The remaining discrepancy still requires independently measured
lateral flows, withdrawals, tributary/drain storage and rating uncertainty.

![Measured stage storage on identical covered intervals](results/20261204-storage.png)

The [full results](results/20261204-storage.json) retain every case, interval,
boundary volume, stage increment and range check. The
[metadata audit](results/20261204-metadata.json) retains exact source links and
historical field-stage matches. Adjacent-reach/exterior volume cancellation
closes within 3.73×10⁻⁸ m³, numerical roundoff only.

## What is independently constrained

The [plan](plan.json) was frozen before new stage retrieval. The previous April
and November budgets had already been examined; these are diagnostic windows,
not untouched forecast holdouts. The cases use all positive complete channel
measurements between April 1, 2016 and April 1, 2026, with identical fixed widths
in both seasons. The empirical p10, median and p90 values are **sensitivity
assumptions**, not statistical uncertainty intervals or proven reach-wide bounds.

| Gauge | Complete width measurements | Width p10 / median / p90, m | Measured discharge range, m³/s |
|---|---:|---:|---:|
| [Wilkins, 11390500](https://waterdata.usgs.gov/monitoring-location/USGS-11390500/) | 64 | 61.26 / 71.02 / 86.29 | 87.78–744.73 |
| [Verona, 11425500](https://waterdata.usgs.gov/monitoring-location/USGS-11425500/) | 67 | 147.71 / 154.84 / 178.80 | 152.91–2220.04 |
| [Freeport, 11447650](https://waterdata.usgs.gov/monitoring-location/USGS-11447650/) | 376 | 173.74 / 181.05 / 193.09 | 10.90–2494.71 |

The widths represent gauge transects, sometimes displaced from the actual gauge,
and do not survey every bend or connected floodplain. Their dates and ranges are
retained, together with exact-time USGS field-stage matches for all 64 Wilkins,
all 67 Verona and 327 Freeport measurements. The corresponding historical local
gage-height ranges are 25.86–49.15 ft, 9.38–36.74 ft and 101.98–119.83 ft. Field records
do not establish historical absolute datum stability; those ranges describe
representativeness rather than a verified stage–volume rating.

The fixed reach lengths are 63.4445 km from Wilkins to Verona and 52.855 km from
Verona to Freeport, taken from the **November 25, 2026 line geography**, which
postdates April. The widths predate April. This test does **not** reuse the
Gridley 1987–1998 upstream geometry proxy previously considered for lower Feather
transit. No lower-Feather geometry has been upgraded by this calculation.

## Storage, clocks and coverage

For each covered interval, integrate a linearly varying fixed width and a
linearly varying **temporal stage change** along the reach:

```
ΔS = L/6 × [(2Wu + Wd)ΔHu + (Wu + 2Wd)ΔHd]
unresolved volume = measured inflow − measured outflow − ΔS
```

This is the exact integral under the stated tangent assumptions. A storage gain
consumes positive net inflow; release has negative ΔS. It is not a surveyed
nonlinear stage–volume curve. Length and width are metres; stage feet convert
using 0.3048 m/ft; storage is cubic metres.

Wilkins and Verona use the USGS 63160 NAVD88 water-level series. Their paired
local 00065 series differ by exactly −1.28 ft and −0.90 ft, respectively, throughout
the retrieved April/November records. Freeport has only local 00065 stage in the
current metadata. Its old 100 ft-below-NGVD29 datum is **not** assumed to be a
verified 2026 NAVD88 conversion. Constant offsets cancel in temporal differences;
absolute heights from different datums are never interpolated together. The
local/NAVD88 copies share a sensor and cannot independently exclude a common
undocumented datum shift. Freeport's constant-datum assumption remains explicit.

USGS timestamps are explicit UTC. Existing CDEC flow inputs retain their
year-round PST source clock, including April. The new stage series must cover
both interval endpoints without a gap longer than 1350 seconds; flags, invalid
values and conflicting duplicates remain missing. Interior invalid knots cannot
be skipped. Every storage case and its zero-storage comparator use exactly the
same further intersection of the previous all-boundary common support.

Stage changes are summed **over each covered interval**, not across the missing
parts of a window. Full-window endpoint changes must not be subtracted from a
gapped flux integral. Both original and expanded boundary residuals are
recomputed on this mask. Internal Verona flow cancels algebraically when the two
reaches are combined, while storage from both reaches remains included. Flow and
stage can share sensor/rating errors; this is not an independent discharge audit.

## What still prevents complete storage closure

DWR's [2010 Sacramento survey metadata](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer/53?f=pjson)
covers approximately 117 river miles from Verona to Hamilton City. Its vertical
values are **NAVD88 feet in the Z attribute**, while the service geometries have
no elevation coordinate. The public point queries attempted here timed out;
no actual survey points have been incorporated. Even a successful download
needs bank/levee closure, a datum audit and an assessment of sixteen years of
channel change before it can support a credible 2026 volume integral.

The [2010 Delta/tributary survey](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer/54?f=pjson)
explicitly describes poor or absent survey access in Bear, Knights Landing Ridge
Cut and much of Natomas Cross Canal. The [2019 Sutter survey](https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_Singlebeam_Bathymetry/FeatureServer/47?f=pjson)
covers only part of that bypass. These are useful acquisition leads, not a
complete contemporary inventory. The 2023 Sacramento raster is near Clarksburg,
downstream of Freeport, and does not modernize these two reaches.

The follow-up download audit recovered the [official DEM4.3 package metadata](https://data.cnra.ca.gov/dataset/san-francisco-bay-and-sacramento-san-joaquin-delta-dem-for-modeling-version-4-3),
including exact raster/source URLs. Its March 2025 package date does **not**
mean every reach was resurveyed then: North Delta's 2m tile remains the November
2020 product, incorporating a 2019 Sacramento survey below the American River;
Yolo's tile remains May 2020. These rasters use NAD83/UTM zone 10 metres and
NAVD88 metres. The older source-shapefile download returned HTTP403, which was
retained as unavailable. No restricted resource was bypassed or raster silently
substituted into the declared test.

A separate [USGS February 2011 swath survey](https://www.usgs.gov/data/bathymetry-and-acoustic-backscatter-data-sacramento-river-feather-river-knights-landing)
covers about 12 river miles between Verona/the Feather confluence and Knights
Landing, with RTK positioning. It is a useful partial upper-reach acquisition
lead. The [2017 merged DEM report](https://pubs.usgs.gov/publication/ofr20171067)
documents coverage extending to Knights Landing and the Yolo Bypass, plus mixed
older survey sources and gaps; it does not reach all the way to Wilkins. These
sources provide a concrete next step for a bank-and-datum audit, without
pretending this round has already integrated a complete surveyed storage law.

Modern Sutter and Natomas flow, actual Knights Landing gate discharge, municipal
and agricultural withdrawals/returns, and storage in tributary gauge-to-mouth
reaches, drain channels, floodplain and banks remain unknown. The newly checked
[RD1500 archive, A02926](https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02926&source=map)
contains daily flow from 1975–2003 and stage from 1981–2003; it supplies an operator
and location lead, not current-event flow. No retired rating or pump capacity is
substituted for a 2026 discharge observation. CDR−RCS continues to describe the
expanded drain control volume, not a direct measurement at the Knights Landing
gate. Missing Fremont crest and Sacramento Weir flow remain missing. The prior
Big Notch/FWB warning about uncertainty below 500 cfs remains in force; near-zero
readings are not promoted to exact flow constraints.

The next useful measurements are synchronized, datum-surveyed stages and modern
bank-complete cross-sections along the two mainstem reaches **and the connected
tributary/drain volumes**, plus current Sutter/Natomas/Knight's Landing and
withdrawal/return records. These would distinguish a storage explanation from
omitted inflow and discharge-rating bias without fitting one to the other.

## Reproduce

Retain the immutable April inputs and the prior bypass observation archive. The
new runner checks their hashes and rejects changed prior results. Stage/source
bytes, declaration time and metadata receipts are archived independently.
Retrieved stage records are provisional, retrospective observations, not an
archive of information demonstrably available at an April or November issue time.

```sh
python tools/validation/river_storage/prepare.py APRIL_DATA OBSERVATIONS
python tools/validation/river_storage/run.py \
  APRIL_DATA BYPASS_OBSERVATIONS OBSERVATIONS NEW_RESULT
python tools/validation/river_storage/metadata.py \
  SOURCE_METADATA OBSERVATIONS NEW_RESULT/results.json metadata.json
python tools/validation/river_storage/plot.py NEW_RESULT/results.json storage.png
```

For exact replay, use retained observations rather than downloading revisions.
Seven focused fixtures cover exact geometry integration, constant datum offsets,
the storage sign, adjacent/exterior conservation, identical masks, missing
interior knots, duplicate/flag/sensor rejection and no gap bridging. Independent
review also checked 1,000 random integrations against Gaussian quadrature.
The [independent result review](results/20261204-independent-review.json) then
recomputed all 384 storage/residual/reduction values, all 36 stage-change summaries
directly from the ten hashed USGS responses, and all nine width quantiles. It
confirmed exact prior flux/mask parity and published-versus-compute byte equality.

The original [stage observation bundle](results/20261204-observations.tar.gz)
preserves the prepared data, declaration and ten raw source responses. The
[source-evidence bundle](results/20261204-source-evidence.tar.gz) preserves
metadata, field measurements, public footprint/index records and failed-request
receipts. It contains no credentials. The
[execution receipt](results/20261204-receipt.json) links their hashes and both
identical compute outputs.

The Bay compute replay used 0.411 CPU seconds. An identical verification replay
used 0.410 CPU seconds and 99.68 MB peak memory, with effective 1 CPU, 8 GiB and 60 second
startup limits recorded. The first transient unit was garbage-collected before
property capture, so its subsequent default properties are explicitly rejected
as evidence of effective limits. Both result files are byte-identical. The
standard research worker and reserved weather timer were verified active after
the run; no production checkout or live physics changed.
