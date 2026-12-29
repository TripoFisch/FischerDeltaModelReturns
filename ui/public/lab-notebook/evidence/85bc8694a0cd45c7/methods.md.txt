# How the transfer was checked

Numerical procedures and site windows were frozen at 07:20:55 UTC on 29 December 2026. The 2020 fit was frozen at 07:22:05. The first 2022 request began at 07:22:14. The transfer results were recorded at 07:22:53. The [2020 choices](chosen.json), [transfer ledger](evaluated.json), [primary and sensitivity effects](effects.json) and [original request register](registry.json) preserve the sequence.

## Image dates and rights

USDA National Agriculture Imagery Program orthophotos were sampled from CDFW's [2020 service](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2020_4Band/ImageServer) and [2022 service](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022_4Band/ImageServer), using the same method as the [earlier source audit](../bay_survey_aerial_20261229/methods.md). Both state catalog listings specify Creative Commons Attribution. Each area was sampled on an identical grid in both years at about 1.26 to 2.72 m spacing. All 30 requests succeeded. The total response size was 44,671,768 bytes.

The [USDA 2020 footprint index](https://imagery.geoplatform.gov/iipp/rest/services/NAIP/NAIP2020_CONUS_AcquisitionDates/MapServer) and primary tile names agree at all six sites. The 2022 dates come from the acquisition token of each intersecting primary tile, following the [NAIP naming guide](https://www.usgs.gov/centers/eros/science/national-agriculture-imagery-program-naip-data-dictionary). The year-specific source metadata are retained in observations-2020.json and observations-2022.json. The encoded day can describe an image mosaic rather than each pixel.

## What was visible

| Window | 2020 | 2022 | Interpretation of the two dated photographs |
| --- | --- | --- | --- |
| Keswick | July 13 | July 17 | A river corridor with a narrow crossing between the registered gauge and a marker on the western edge. The downstream end changes texture, which cannot establish a change in hydraulic regime. |
| Bend Bridge | July 13 | July 17 | The model follows the curving Sacramento. The marker is closer to its eastern margin, well downstream of the registered point. |
| Colusa | July 9 | July 9 | A bridge is near the marker, with a broad channel bending downstream through cultivated land. The registered gauge is downstream. |
| Freeport | June 17 | June 21 | Both paths coincide along a broad channel. The mapped field marker is at the crossing. The registered point is farther downstream. |
| Fair Oaks | June 17 | June 21 | The corridor includes a dam and road bridge. An upstream registered position and downstream bank marker are visually distinct even where most of the axis passes through visible water. |
| Ripon | June 17 | June 14 | The marker is close to a large road crossing. The registered gauge is downstream amid tight meanders. Trees and a bridge obscure the water surface. The revised path follows more of the visible bends. |

The images describe summer water and bank cover. A wet-looking pixel may be shaded vegetation. A point can be within tolerance of either branch where a river doubles back. No automatic channel connection or gauge relocation follows from these observations.

## Registered criteria

All 761 scoring positions were assessed against three unchanged green-minus-infrared thresholds. The 2020 optimizer penalizes lateral movement, sudden changes in displacement and distance to visible water. It favors interior points without estimating water depth. The test weights each river equally and independently repeats with equal weight on each of the six windows. At the primary threshold, equal-river support within 5, 15 and 30 m moved from 78.33%, 85.42% and 95.42% to 94.58%, 96.04% and 96.88%. Mean river median distance moved from 4.63 to 0.90 m and the mean 90th percentile from 12.61 to 8.83 m.

The selected center approach met the registered spatial test as did the smoothed, continuity and combined-mask controls. Choosing a new favorite on these data was excluded. Local nearest-water and chord-midpoint rules failed on length. At Ripon they would increase length by 19.2% and 27.6%. The chosen method increased the fitted segment by 4.12% and introduced no new crossings, backward steps, shifted endpoints or zero-length steps. The earlier study still has its own strict failure due to a saturated threshold.

At Ripon the 2022 primary water check passed at 15 of 48 eligible offsets with the original line and 48 of 48 with the new line from the registered station. Both lines were already at 48 of 48 from the alternative projected origin. At Freeport, 250 of 325 rows cannot be assigned a signed distance. Seventy-five lie outside the registered study window and inside the alternative projected one. There are no comparable Freeport offsets. The full six-station offset requirement therefore fails.

## Field comparison and uncertainty

The closest seven-day window has zero matched registered sections in 2020 and only three at two sites in 2022. Even at 31 days, the projected origin gives five matches in 2020 and six in 2022. The 20-section minimum fails. Widths are reported for the old path's nearest chord, summed wet width and total span, followed by the same three for the selected path and the earlier geometry estimate at observed discharge.

Historical field measurements had already been examined. They test a mechanism at known discharge. All intervals below use 4,000 paired draws, and a positive improvement means smaller error. The selected path with the registered station and the wide Manning response gives the following root mean square log errors.

| Field sample | Area | Width | Depth |
| --- | ---: | ---: | ---: |
| 2023 original at 6 sites, 79 rows | 0.08411 | 0.11320 | 0.14208 |
| 2023 revised | 0.08424 | 0.11489 | 0.14277 |
| 2024 original at 6 sites, 94 rows | 0.10273 | 0.12692 | 0.12137 |
| 2024 revised | 0.10225 | 0.12708 | 0.12208 |

The 2024 area improvement interval is −0.00002 to +0.00105 by station and −0.00022 to +0.00124 by visit. For 2023 width both intervals are negative. At Ripon alone, 2024 area error falls from 0.18356 to 0.18203 and width from 0.08538 to 0.08283. Depth worsens from 0.14809 to 0.15005. None of the area responses passes at all six sites or over the complete watershed of 26 stations in 2023 and 30 in 2024. The earlier [field archive](../bay_channel_surveys_20261229/README.md) is retained unchanged.

At Ripon the entire fitted path adds 141.8 m, of which 25.1 m lie downstream of the registered station. At measured local velocity that latter difference implies a median shift of 39 seconds in 2023 and 64 seconds in 2024. The corresponding visit-resampled intervals are 33–65 and 42–65 seconds. Neither the local velocity, prior fit, kinematic nor long-wave alternatives exceed a 900-second model interval for any of the 173 observations. These calculations isolate a path-length effect. They do not observe a discharge pulse or establish a timing gain.
