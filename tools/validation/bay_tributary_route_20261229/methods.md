# From an upstream rain forecast to three mainstem flow estimates

## Source and date commitments

The [previous tributary study](../bay_tributary_rain_20261229/README.md) retained USGS data at the upstream gauges. This test extends the same storm periods south with a consistent CDEC hourly series at all river gauges. We preserve the USGS comparisons as a measurement sensitivity. California's [water board station table](https://www.waterboards.ca.gov/waterrights/water_issues/programs/drought/docs/mill_deer_antelope_creeks/em_regs_info_order.pdf#page=33) lists the station names and gauge correspondences. See also [CNRFC point definitions](https://www.cnrfc.noaa.gov/documentation/UpperSacramento_definitions.pdf) and the archived [CDEC metadata receipts](crosswalk.json).

Location | CDEC | USGS | NOAA forecast ID
--- | --- | --- | ---
Sacramento at Keswick | KWK | 11370500 | Held regulated boundary
Clear Creek | IGO | 11372000 | Held regulated boundary
Cow Creek | COW | 11374000 | CWCC1 upstream study
Cottonwood Creek | CWA | 11376000 | CWAC1 upstream study
Battle Creek | BAT | 11376550 | COTC1 upstream study
Sacramento at Bend | BND | 11377100 | BDBC1
Sacramento at Colusa | COL | 11389500 | CLUC1
Sacramento below Wilkins Slough | WLK | 11390500 | WLKC1
Moulton Weir | MLW | — | CLSC1
Colusa Weir | CLW | — | CLAC1
Tisdale Weir | TIS | — | TISC1

The [older issue calendars](../bay_tributary_rain_20261229/methods.md) are both development at this stage. File suffix **dev** means November 2024 and **check** means January and February 2023. The **test** dates are December 5 and 19, 2023, January 16 and 30 and February 6 and 20, 2024. Weather is sampled on December 5, January 30 and February 20. Code, prior results and four comparison choices were [locked](before-route.json) before collecting CDEC and issued weather or river forecasts for those periods. Previously retrieved Daymet files span full historical calendar years. Only the earlier windows are examined in the separate hindsight calculation. The forecast functions have no dependence on that later weather. This is a historical test, with some years represented in related studies.

Every issue uses the 12 UTC NOAA cycle with a 20-hour publication allowance. Daily means go from 08 to just before 08 UTC on the dates tested. The final allowed measurement for startup is at 10 UTC on the nominal day, including a three-hour lookback. Standard-time windows avoid daylight-saving transitions. The primary 14-day comparison uses 336 hours beginning at nominal plus 20 hours. The deterministic forecast has nine full days on this clock. Both products must have source timestamps before the first scored hour. Original receipt times, revisions and live service availability remain unknown.

CDEC sensor 20 supplies discharge in cubic feet per second. One cubic foot per second is 0.028316846592 m³/s. Require at least 18 valid hourly readings per daily mean. Negative discharge in these one-way station records is treated as an invalid status, as are nulls and readings of a million cubic feet per second or more. Archive all flags and matching observation labels. Normalize both padded and unpadded timestamps by parsing, never by slicing the date text. The repeated endpoint in two batches must agree. No wet weir observations are inferred on missing days.

The [clock test](prior-clocks.json) compares on-hour readings on six gauges against the exact USGS winter times and separate matched daily means. The [revision test](revisions.json) adds reported mean daily discharge, CDEC sensor 41. The three error columns there are hourly CDEC average versus USGS daily mean, CDEC daily mean versus USGS daily mean, and CDEC hourly average versus CDEC daily mean. Each largest discrepancy preserves both flags and all three values. These agencies can mirror a common instrument. A difference does not establish a failed gauge.

## Hindsight diagnostic

Use [the earlier Daymet sampling locations](../bay_tributary_rain_20261229/daymet-training.json) from the three watershed polygons and later daily precipitation and temperature from [Daymet V4 R1](https://doi.org/10.3334/ORNLDAAC/2129). Three 1 km pixels cannot resolve an entire mountain watershed. The reported sums cover the first partial day, scaled to 20 hours, and fourteen following days. They do not verify subdaily precipitation phase. In [the retrospective calculation](hindsight.json) the original approved USGS launch states and daily targets are unchanged. This isolates which weather component might be limiting the earlier experiment.

- **Forecast** retains the archived GEFS total and timing.
- **Observed** replaces both with later Daymet estimates.
- **Timing** uses the distribution of the later daily rain with the GEFS total.
- **Depth** uses the GEFS shape at the later rain total.
- **Liquid** includes only estimated precipitation falling where daily mean temperature exceeded freezing.

Only the first comparison is eligible as a reconstructed forecast. The other four give no performance guarantee. They use information unavailable at issue time and are excluded from the three-station predictions.

## The water already moving

Station positions are from the [regional river centerline](../../../regions/sf-bay-delta/river.json), assembled using USGS NLDI. The mapped distance is approximately 187 km between Bend and Colusa, followed by 40.5 km to Wilkins. A bend increases the flow path relative to straight-line distance. The corresponding ratios are about 1.54 and 1.56. Treat this as a modern map, not evidence of an unchanged historical channel.

[Timing weights](lag-fit.json) use CDEC mean daily discharge on complete records in 2018–22. At each reach fit a nonnegative regression of changes in downstream discharge on upstream changes at lags zero to four days, then normalize weights to conserve a pulse. The mean lag is 33.2 hours into Colusa and 11.5 hours to Wilkins. A second control uses exactly 1.2 m/s. A third lets celerity vary as flow to the power 0.4 with at most four days of transit. That power follows wide, uniform Manning flow with fixed width and slope. A routed pulse occupies the two nearest time bins, with its total preserved including the tail. Seven preceding days and the latest pre-issue measurement represent water already travelling. Holding the initial rate through the gap between measurement and launch is an approximation.

The **fitted** response applies the median historical discharge offset. It does not include unmeasured tributary hydrographs. **Soft** approaches a high historical channel flow smoothly. **Bypass** lowers flow above a fitted threshold. It reached a zero additional loss coefficient into Colusa and 0.66 into Wilkins. The **store1** and **store3** trials temporarily hold that excess and let it re-enter the channel with one- or three-day storage when flow is below the pivot. The storage trials test a limiting case of local bank return. They do not assert that flood bypasses rejoin above the next gauge. The [state flood-control map](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/Flood-Management/Flood-Planning-and-Studies/Central-Valley-Flood-Protection-Plan/Files/CVFPP-Updates/2022/2022-SPFC-DescriptiveDoc_Final.pdf#page=50) shows a more complex network.

We fitted three winter-specific variants on December–March days within the same training years. An offset and a positive gain test additional lateral supply. The segmented **winter-capped** form fits lower-flow gain between one and two, plus a reduced upper slope and a breakpoint at a historical flow quantile. At Colusa the [winter fit](winter-fit.json) increases at about 1.80 times incoming discharge up to a 649 m³/s pivot and 0.33 above it. At Wilkins the rates are about 1.05 and 0.27 around 558 m³/s. These are empirical flow relationships. Their differences blend unobserved tributaries, measurement error, storage, withdrawals and overflow. The volume files give estimated lateral input and diverted water in million m³ and enforce the balance at each step. They do not verify any individual weir. The separate weir scores are restricted to measured spill days and cannot establish false-positive rates in dry conditions.

## Forecast candidates

- **Hold** and **prior** keep the latest measured flow and the previous daily mean, respectively. **Mean** and **median** retain the unmodified HEFS mean and median of daily member values. **Det** retains the shorter deterministic product.
- **Hold** or **mean** followed by a route name starts from the corresponding Bend value and routes locally. Other NOAA station values are excluded from that routing. All **mean** cases share a river input with the external benchmark.
- **Local** uses the earlier linear rainfall response or the soil reservoir, followed by the branch sum and downstream bypass. **Direct** retains forecast timing. **Growing** spreads a precipitation pulse by 0.2 days initially, increasing by 0.08 days per lead day. **Spread** uses a one-day width. Both normalize the discretized Gaussian within the forecast. **Shift** moves equal amounts a day earlier and later, with the edges clipped. Each test retains the original precipitation total. **Season** repeats the historical temperature-phase allowance.
- **Blend** briefly favors the measured initial discharge under high-flow conditions. **Wet** mixes the linear rule and soil response according to the current fraction of each tributary's historical high flow. **Rank** uses the percentile of the most recent 14-day mean.
- **Motion** applies different channel methods to the same increasing-width linear rain calculation. The three **motion-winter** alternatives use the increasing-width soil reservoir. **Motion-bypass** and **local-growing-linear** are identical checks on the wiring.
- **Anchor** applies an additive observation correction. **Mix** averages native and physical predictions. **Half** adds half the difference between routing local rain and routing NOAA's Bend flow to the direct HEFS forecast. **Stage** reduces the fraction as forecast flow rises relative to the historical 95th percentile. **Soilstage** repeats that correction with a soil reservoir. **Agree** applies only the smaller of the two corrections and only where they point the same way. These are shared-input estimates.

For the same weather issues we examine the native HEFS central 80% interval, its union with the linear physical trial, a bounded symmetric widening growing as the square root of lead, and shifting the interval toward the physical estimate at unchanged width. The interval score is width plus ten times distance outside the range. Lower scores reward narrow ranges that still contain the observation.

## Audit

The software rebuilds all cases after removing every gauge observation later than the cutoff and checks exact equality of predictions, ranges and water accounts. High days use the fitted local 95th percentile. The shared scoring program masks its unused fourth column on every day. Results compare common site-days only. File suffix **full** includes every available issue. **Rain** uses only the three with GEFS samples per group. Issues overlap. A repeated large storm is not independent forecast evidence. The 5% rating stress is illustrative. Any registered veto blocks advancement, even if a pooled score improves.

