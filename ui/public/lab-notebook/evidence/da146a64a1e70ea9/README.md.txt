# From the Martinez boundary to the low-salinity zone

Seven registered tests, December 27, 2026. This local work separates model errors from errors in how a measurement is located or timed. All four historical starting groups in December have been used in development. The earlier four salt replays have also been studied before. No protected forecasts were opened and no issued data, site scores or deployed settings changed.

## A close loss at Port Chicago hides a large shared error

In the first group of December starts the two forecasts differed from each other by just 38 µS/cm RMS. Each missed the measurements by about 3,300. Sturgeon was too salty by 1,320 on average. The gap between models was small compared with what both missed. First and later starts cover December 11–14 and 20–25. The two middle groups cover December 15–19. The units below are µS/cm. These are historical replays on common water inputs, with overlapping targets.

| Starts | Forecast pairs | Different reading times | Sturgeon RMS error | DSM2 RMS error | Sturgeon bias |
|---|---:|---:|---:|---:|---:|
| First | 757 | 255 | 3315.63 | 3313.05 | +1320 |
| Later | 639 | 220 | 3121.99 | 3103.87 | +1593 |
| Middle, first | 570 | 212 | 4749.99 | 4784.02 | −3766 |
| Middle, later | 570 | 210 | 4882.70 | 4903.86 | −3425 |

Sturgeon lost nine of ten first-group repeats dropping a start date. Giving each measured time one vote instead switched that result to a small Sturgeon win. The later loss and both middle-group wins survived both checks. This is sensitivity to how many times one tide gets scored. It is insufficient evidence to change the salt physics. Martinez and Mallard Island results, all lead bands and individual date exclusions are in `match.json`. No archived last reading is present for any of those three sites on this ledger. The earlier seasonal replays have separate holds.

## Measure both forecasts at the gauge time

The December studies paired a nominal hourly target to a reading within half an hour. Port Chicago frequently reported 15 minutes earlier. Interpolate both hourly model values to the gauge clock only where they bracket it on the same run. Never alter gauge readings. Of 23,192 primary pairs, 11,326 were exact, 11,666 could be interpolated and 200 lacked a bracket. Of the retained readings, 275 crossed a nominal band boundary. Lead bands use the same original target in both comparisons.

| Starts | Exact | Interpolated | Missing bracket | Wins vs DSM2, nominal → aligned | Wins vs hold, nominal → aligned |
|---|---:|---:|---:|---:|---:|
| First | 11326 | 11666 | 200 | 30 → 30 of 31 | 7 → 7 of 24 |
| Later | 9529 | 9854 | 187 | 28 → 29 of 31 | 6 → 6 of 24 |
| Middle, first | 8512 | 8989 | 94 | 29 → 29 of 31 | 9 → 9 of 24 |
| Middle, later | 8507 | 8985 | 93 | 29 → 29 of 31 | 7 → 8 of 25 |

On common primary pairs, Port Chicago RMS errors went from 3313.7 to 3284.1 and 3311.1 to 3281.0 for Sturgeon and DSM2 respectively. The loss remains. Collinsville changed sides on the later DSM2 check and Prisoners Point on the middle later hold. Keep this as a sensitivity analysis. Future comparisons should preserve output on the native sensor clock where possible. Linear interpolation of stored hourly predictions can smooth the tide.

## What this means for habitat

The surface conductivity proxy crosses 2,640 µS/cm between Mallard Island (74 km), Collinsville (CLL, 81 km) and Emmaton (92 km). Keep CLL separate from the CSE monitor in the seasonal study. We tested leads 24–47, 48–71, 72–95 and 96–119 hours. With three readings required on the exact same second, none of 120 possible days had 18 matching hours. The first two gauges usually reported 15 minutes before the target and Emmaton at the target.

A separately registered daily test kept the 18-hour rule and required all three gauges to be within 15 minutes of each common hour. Compare each forecast at that gauge’s own time, then calculate the daily mean at each station and interpolate the crossing. Of 80 eligible days every measured crossing fell between Collinsville and Emmaton. Sturgeon found that reach 58 times and DSM2 59. The remaining model estimates lay inland of Emmaton. Neither produced a reversed gradient. On the 58 days both found the front, mean distance errors were 1.27 km for Sturgeon and 1.32 km for DSM2. Results at unadjusted targets were almost identical. None had complete holds. The 22 misses matter more than a small distance difference on successful days.

The incomplete transect, overlapping days, and single observed reach limit inference. This measures a daily surface proxy. It cannot validate filtered X2, the salt wedge near the bed, or fish behavior. Check why the two models leave Emmaton too salty before interpreting habitat extent.

## Where Port Chicago is measured

Project CDEC coordinates from `overlays.toml` onto each of 553 directed archived polylines using a local WGS84 tangent plane. Convert fractional position to the hydraulic length of the channel. On channel 438, PCT lies about 211 m from the line and 759 m from node 362. The RSAC064 sample is at 2,905 m. That puts the station projection 2.15 km upstream. The local configuration documents a station move in 2019. The NOAA tide station is separate. At Mallard Island the discrepancy was only 33 m. Martinez projects to the model end, about 764 m from it.

The four replays used the original initialized forecast and additional passive samples at both ends and each quarter of 438. Interpolate those five samples to the geographical fraction without fitting a distance. The column marked projected is only a spatial sensitivity. The historical December ledger above uses whole channels, so do not apply this distance directly to its scores.

| Start | Paired readings | Model bias | RMS error at original point | Projected | Hold | Squared error due to mean bias |
|---|---:|---:|---:|---:|---:|---:|
| Sep 3 | 1280 | −1759 | 2223 | 3561 | 4267 | 63% |
| Oct 3 | 1274 | −2845 | 3126 | 4603 | 3867 | 83% |
| Nov 2 | 1290 | −2109 | 2487 | 3714 | 3793 | 72% |
| Nov 19 | 796 | −556 | 2368 | 3101 | 4263 | 6% |

Moving upstream would expose a larger salt deficit on every test. Do not choose the location with the lower error. Verify installation dates, depth and the precise instrument independently before changing the operator. The denominator for the last column is total squared error on matched readings. Weighted variation of daily offsets and within-day deviations make up the rest. Daily deviations from the matched means provide a tidal timing diagnostic. Peak correlation was within 15 minutes of zero lag in every window on common interior timestamps. This cannot explain a persistent deficit of this size.

## A separate boundary problem

At Port Chicago, daily variation in error explained 42% of the November 19 squared error and variations within a day another 52%. For the first three windows no MRZ conductivity readings were available in these snapshots. For November 19 we matched the sole sea concentration at node 361 with 306 CDEC Martinez readings. The prescribed input missed the gauge by 4,166 µS/cm RMS and 96% of its squared error was within days. Over 302 simultaneous times the average Martinez to Port Chicago difference was 7,040 in the model and 6,652 measured. This identifies missing variability at the sea end. It does not establish which part is advected inland. Test a tidal boundary on held-out storm data with pre-issue inputs.

## Counting time at each gauge

The previous initializer could reject an hourly gauge simply because another one reported every 15 minutes. The candidate requires measurements in at least 13 different hours of the previous 25, using each sensor separately. Keep all original matched samples for each accepted average. A five-hour burst no longer qualifies. No new parameter is fitted. The validation subclass assumes the frozen five-minute step and checks it. A reusable implementation should derive the step from the clock.

The three complete windows retained exactly the original predictions and 34, 32 and 33 input gauges. On the sparse November 19 run, 17 rather than eight gauges contributed. The 58 withheld daily errors averaged 730.66 instead of 747.50 µS/cm. Days 3–5 improved from 410 to 356 and days 6–10 from 553 to 514. Days 1–2 worsened from 595 to 601 and days 11–14 from 1,421 to 1,452. Collinsville got worse. No station or lead group regressed more than 2.21%. Total over 394 withheld gauge-days fell from 567.75 to 565.27, compared with 565.57 using equally weighted hourly averages, 705.29 without initialization and 571.71 holding a reading at most six hours old. Holding steady still had lower pooled RMS error, 937 versus 952. Keep the coverage rule for independent research only. The whole improvement depended on a single sparse event. No comparable DSM2 output was present on the seasonal support.

## Reproduction and limits

From the repository with the model Python dependencies available, run `python tools/validation/bay_port_20261227/verify.py` with `python` on the import path. It rechecks all seven studies and the artificial gauge tests. See the per-study plans, JSON and scripts in this folder. The source of the paired December rows is the thirty-first scorecard experiment. To repeat the centerline search use `position.py ARCHIVE_PARENT/amber24/extract.zip` in a separate copy. The retained line subset verifies the nearest candidates. The original archive is needed to repeat the full search.

For exact replay use the same offline environment and inputs as the previous seasonal study. Run `capture.py PACKAGE CASE` in empty research scratch with the September 3, October 3 and November 2 names `sep03`, `oct03`, `nov02` and the frozen-20261204 package. Use `nov19` with nov19-frozen. All four own-water runs used 553 channels. Each of the first three spans 336 hours after seven days warming up. The November 19 issue at 12 UTC has 332 hours, sparse observations and a 20-hour last day. Archived boundary conditions include later observations in the historical cases. No future observations entered the initial adjustment. These replays cannot establish live skill.

Four one-thread tasks ran together on the local research guest in 428 seconds with a combined peak of 4,233,330,688 bytes. Both sets of 53 archived files passed manifest checks before and after. The offline native module SHA-256 was `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`. Original predictions and water matched exactly. The largest unaccounted conductivity-volume fraction was below 0.55 parts per million. Regenerate the JSON summaries only from checked copies. Output hashes are sensitive to serialization, especially when repacking NPZ files.
