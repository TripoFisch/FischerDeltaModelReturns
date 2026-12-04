# Recent rain: what entered the model and what remains missing

The December 3, 2026 Pacific-time review confirms substantial recent rainfall.
It also distinguishes **complete recent rainfall ingestion** for the five
runoff catchments from **incomplete forecast weather and runoff physics**.
Rain is not a single missing multiplier that can safely be added to every
river inflow.

## Rainfall over the same twenty-one-day period

The complete comparison period is **November 12, 04:00 to December 3, 04:00
PST** (12:00 UTC at both ends). CDEC sensor 203 explicitly reports 4am-to-4am
incremental precipitation. All mountain gauges below have 21 of 21 records.

| Point gauge | Rain, inches | Rain, mm |
|---|---:|---:|
| Shasta Dam | 10.12 | 257.0 |
| Mount Shasta | 6.48 | 164.6 |
| Mineral | 8.18 | 207.8 |
| Brush Creek | 12.76 | 324.1 |
| Blue Canyon | 9.99 | 253.7 |

[CDEC measurements](https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?Stations=SHS,MTS,MIN,BRS,QCY,SVL,PFH,BLC,8SI,SAE,SOC,SFS,CSU,BRY,ELG,EGN,RNC,SMF,FDL&SensorNums=45,203&dur_code=D&Start=2026-11-12&End=2026-12-04)
and [sensor/interval metadata](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SHS).

Do not substitute these point totals for catchment-average rainfall. The
model's Stage IV area means over the same period are:

| Model polygon | Rain, mm | Valid daily intervals |
|---|---:|---:|
| Dry Creek into Mokelumne | 141.15 | 21/21 |
| Calaveras near Stockton | 99.42 | 21/21 |
| Laguna Creek | 123.67 | 21/21 |
| Badger Creek | 123.66 | 21/21 |
| Dry Creek into Putah | 127.22 | 21/21 |
| Delta area diagnostic | 101.79 | 21/21 |
| Bay area diagnostic | 149.39 | 21/21 |

The five catchment series contain no missing or invalid daily values in this
period and match the cached source grids exactly. The regional area rows are
diagnostics; their presence does not prove they force the hydraulic engine.
The Bay has twenty-one valid daily means, but seven days (November 27–December
3 bucket ends) cover only 516 of 577 selected cells, about 89.4%. Its total
therefore has incomplete spatial support on those days; none of the five
runoff catchments has a partial-area day in this window.
The Yolo and Putah corridor diagnostics have six missing early days, while the
five actual runoff catchments are complete. Small source-grid discrepancies
on four diagnostic corridors remain unexplained; geometry/revision attribution
is not resolved by this audit.

Nearby point gauges also show rain, with incomplete support: Stockton Fire
4.48 inches over 20 of 21 reporting dates; Laguna Creek 4.01 over 19; Rancho
Cordova 4.57 over 19. These generic sensor-45 dates do not establish the same
4am interval. No missing days were filled or totals scaled to twenty-one days.
The earlier provisional sensor-45 Shasta/Blue Canyon sums must not be mixed
with the complete sensor-203 table above.

Wetness is not geographically uniform. DWR's December 3 Northern Sierra
index report puts November at 152% of average, but the water year to date at
102%. This establishes neither an extreme-event return period nor uniform
basin-wide abnormality. [DWR precipitation index report](https://cdec.water.ca.gov/reportapp/javareports?name=TAB_ESI.pdf).

## The concrete fourteen-day weather gap

At the audit origin **December 4, 06:00 UTC** (December 3, 22:00 PST), all
five catchments have the same forward coverage to December 18, 06:00 UTC:

| Lead days | Valid rain forecast | Missing rain |
|---|---:|---:|
| 1–7 | 168 hours | 0 hours |
| 8–14 | 0 hours | **168 hours** |

The preceding ten-day runoff initialization has 222 hours of measured rain
and 18 hours of forecast rain, with no missing hours. This differs from the
much longer archived Delta setup, whose published metadata reports other
historical gaps; those counts must not be assigned to this complete recent
catchment window.

The runoff fallback numerically uses zero for absent rain and reports missing
hours in the publication assumptions. An absent forecast is not evidence of
dry weather. The latest audited publication is already marked degraded.
The weather adapter retains the NWS grid's `properties.updateTime` in the
value qualifier, as well as the store's retrieval/write time. That grid update
is not a native NWP model initialization time, and the current store does not
preserve all superseded forecasts. These current-store counts therefore do
not reconstruct what was available at each historical forecast origin.

NWS documents its grid forecast as seven days. A longer weather ensemble is
therefore needed. NOAA GEFS provides 31 members through sixteen days, but
product choice matters: the NCO inventory's 0.5-degree member files reach
hour 384, while its listed 0.25-degree selected-parameter subset stops at
hour 240. More spatial detail does not imply a complete fourteen-day horizon.
[NWS API documentation](https://www.weather.gov/documentation/services-web-api),
[NOAA EMC forecast systems](https://emc.ncep.noaa.gov/emc/pages/ncep-numerical-forecast-systems.php),
[NCO GEFS product inventory](https://www.nco.ncep.noaa.gov/pmb/products/gens/).

## How rain currently affects the physical model

Measured river discharge takes priority where available; NWM/RFC and other
configured forecast boundaries already carry a modeled watershed response to
weather. The five virtual catchments then use NWM's storm component and a
curve-number fallback driven by Stage IV daily rain and NWS forecast rain.
Daily observed rain is spread uniformly across twenty-four hours. Measured
flow can override the fallback, so a poor fallback experiment is not itself
proof that the published measured-flow segment has that same error.

Within the Delta, island withdrawals/returns use reference DICU and the
configured depletion correction. **`wetter=false` deliberately retains the
reference on wetter-than-reference days.** The configuration records an
earlier November 19–23 comparison in which the proposed rain correction
worsened nine of ten tidal-flow gauges. Future depletion holds the last
non-rain day. This is a documented approximation, not a dynamic local-rain,
soil-water and drainage model. Re-enabling the rejected correction without
new evidence would not be a demonstrated improvement.

The own-water/flooded-ground solver receives no direct Stage IV rain,
evapotranspiration or infiltration forcing. Ground cells flood through
hydraulic exchange; rain can affect that exchange indirectly through river
and drainage boundaries. As a scale illustration, uniform 101.79 mm rain
over the two modeled ground footprints (30.93 km² total) is 3.15 million m³
before infiltration and evaporation. This is **not measured runoff, a strict
upper bound, or a missing-flow estimate**; it is not all Delta land and some
water may already enter the boundary/drainage accounting.

Earlier Dry Creek tests also show why simply increasing rainfall detail is
insufficient: hourly MRMS worsened runoff RMSE compared with the daily Stage IV
input, while the curve-number model greatly overestimated the observed flow
response. [Paired rain/runoff experiment](rain-input-ablation.md).

## The additional storm-period salinity experiment

After the rainfall concern, a supplemental plan was frozen before running
**November 17, 08:00 UTC to December 1, 08:00 UTC**, with seven days of own-water
warmup. Settings and the eight withheld gauges are unchanged. It covers the
November 18–23 storm and the beginning of the November 29–December 3 episode,
not the entire latter storm. It is a follow-up selected after earlier results,
not a newly untouched validation of the historical parameter choices.

This replay uses archived historical boundaries containing observed,
estimated and reference components. In particular, reference DICU remains;
the harness's `conditional-observed-boundaries` flag does not mean every
boundary was measured. Both branches have identical hydraulics and forcing.
This isolates initialization under those conditions, **not the causal effect
of rainfall or the accuracy of an issued weather forecast**.

| Measure | Free | Initialized | Result |
|---|---:|---:|---|
| Mean relative daily-mean EC error | 18.06% | 12.85% | 28.9% lower |
| Absolute station-day daily-mean MAE | 523.13 µS/cm | 538.76 µS/cm | **3.0% worse** |
| Stations with lower MAE | — | 4 of 8 | Four worsen |
| Day 1 relative-error reduction | — | 70.0% | Strong initial gain |
| Day 7 relative-error reduction | — | 19.5% | Gain fading |
| Day 14 relative-error reduction | — | 3.3% | Little remaining gain |

On day 10 the aggregate relative error is 6.0% worse. Over the whole period,
MAE worsens at Port Chicago (3.8%), Collinsville (14.5%), Antioch (42.1%) and
Jersey Point (25.9%). The relative and absolute metrics weight the spatial
errors differently; one favorable aggregate cannot override those failures.

The paired comparison retains **110 of 112** possible station-days. Bacon
Island's days 3 and 4 fail the fixed minimum of 48 quarter-hour samples;
their missing coverage remains visible rather than being replaced with
another station. All 3,099 simulated ground cells remain dry, so this event
still does not validate flooded-cell exchange or actual inundation.

The earlier three windows improved both aggregate metrics. This wetter-period
follow-up weakens the case for an unchanged global initialization policy;
production assimilation stays disabled. It does not establish that rainfall
alone caused the degradation. The [supplemental results](../../tools/validation/assimilation/storm-followup-results.json)
and [frozen plan, input and runtime receipt](../../tools/validation/assimilation/storm-followup-receipt.json)
retain the unfavorable scores and coverage.

## Priorities supported by this audit

1. Supply horizon-complete, archived ensemble precipitation and retain original
   issue time, member identity, accumulation intervals and missing coverage.
   Pair river/weather members coherently; do not independently add rain-derived
   runoff to boundaries that already contain it. Score days 8–14 separately.
2. Recheck curve-number abstractions, antecedent storage and event hydrograph
   response against observed catchment flows. Test new parameters on separate
   storms before promoting hourly radar or soil-moisture adjustments.
3. Build an explicit local Delta ledger for precipitation, infiltration,
   evaporation, drainage and hydraulic storage. Account for existing DICU and
   boundary contributions before adding a new rain source.
4. Diagnose the initialization regressions at the four downstream stations
   and test declared changes on separate events. The storm replay does not
   validate future weather or direct rainfall physics that it does not include.

The [frozen rainfall evidence](../../tools/validation/recent_rainfall/rainfall-evidence.json)
retains station intervals, daily values, missing dates, primary-source URLs
and retrieval dates. The [model audit](../../tools/validation/recent_rainfall/model-rain-audit.json)
retains actual stored totals, source-grid hashes, hourly forcing coverage,
published assumptions, physical paths and limitations. Live stores were read
with short queries and closed before source-grid processing; production
physics and settings were not changed by this audit.
