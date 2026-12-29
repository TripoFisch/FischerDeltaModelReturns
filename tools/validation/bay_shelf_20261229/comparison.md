# What did the other forecasts get right?

## A 48-hour comparison with NOAA's Bay model

On 14 dates in 2021 we recovered archived **forecast** files from the [San Francisco Bay Operational Forecast System](https://tidesandcurrents.noaa.gov/ofs/sfbofs/sfbofs.html). In the same first 48 hours, the pressure-adjusted research tide had lower centered error at all seven stations. The mean station error was **4.10 cm against 7.19 cm**.

The recorded gauges report local mean lower low water and the model file reports a geoid reference. Remove the average difference at each station on the matched hours of each run. The remaining error measures how well the forecast followed changes in water level. It cannot answer how well SFBOFS predicted the absolute level, including any sustained storm surge. This centering happens in scoring only. It never adjusts a forecast before the observations are revealed.

| Gauge | Starts | Hours | 15 terms | 56 terms | Weather | Published tide | Adjusted tide | SFBOFS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 13 | 623 | 5.56 | 4.11 | 3.79 | 3.91 | 3.62 | 4.78 |
| San Francisco | 14 | 672 | 5.51 | 3.64 | 3.37 | 3.76 | 3.51 | 5.03 |
| Alameda | 14 | 672 | 6.24 | 3.87 | 3.59 | 4.15 | 3.89 | 7.24 |
| Richmond | 13 | 621 | 5.80 | 4.05 | 3.76 | 3.89 | 3.71 | 6.24 |
| Redwood City | 14 | 672 | 8.79 | 5.73 | 5.49 | 6.23 | 6.01 | 15.10 |
| Martinez | 14 | 672 | 6.75 | 4.50 | 4.25 | 5.43 | 5.21 | 6.00 |
| Port Chicago | 14 | 661 | 7.35 | 4.69 | 4.45 | 5.70 | 5.53 | 5.96 |

All columns after hours show centered RMSE in centimetres. The 56-term tide alone averaged 4.37 cm. The archived harmonic tide averaged 4.72 cm. Adding our recent offset and pressure calculation to that harmonic reduced it to 4.49 cm. Holding a single reading gives a flat curve once its mean is removed, with 55.51 cm centered error.

For absolute level on exactly the same 4,593 station-hours, the weighted tide missed by 5.93 cm, compared with 80.93 cm for holding. The corresponding SFBOFS absolute comparison is unavailable.

### How complete is that result?

* Of 98 possible station launches, 96 had at least 40 common hours. January 5 had just 37 usable target hours at Point Reyes. Richmond had only 12 useful readings in the prior 72 hours, so its forecast was withheld. The matching report shows the counted hours for every row. No other forecast used a stale level in place of a missing reading.
* The weather tide was closer than SFBOFS in 12 of the 13 complete launches. On January 26, it was worse, 9.96 cm versus 9.83 cm. Deleting any one launch leaves the overall advantage intact.
* The Alameda forecast point has positive modeled depth but falls about 32 m outside mapped water and the connection crosses 156 m of mapped land. Without it the comparison is 4.19 versus 7.19 cm. Without both Alameda and the large loss by SFBOFS at Redwood City the comparison is still 3.93 versus 5.60 cm.
* Requiring every station at exactly the same times gives 4.14 versus 7.04 cm, on 13 starts. Separate 24-hour comparisons give 4.01 versus 7.08 cm on day one and 3.30 versus 6.86 cm on day two. These shorter tests remove a separate mean on each day and require 20 of 24 hours. They can include some hours missing from the longer comparison.

[Matched files and distances](ncei.json) · [Full score](sfbofs.json) · [Timing and hold audit](cycle-clocks.json) · [Archived Bay model plan](shelf-sfbofs-plan.md)

### What did each system know?

The research runs are reconstructions constrained by the clocks in archived observations. The NOAA runs are operational files from the same initialization. Neither archive provides a complete record of actual public delivery, nor of the observations each service had received at that instant.

| Clock | What the archive contains |
| --- | --- |
| 00 UTC | GEFS control analysis and subsequent pressure forecasts every 12 hours. All 840 index and field timestamps precede the launch. The latest was 06:30:50 UTC on March 30. |
| 08 UTC | Latest allowed measured level and final barometer sample. Every eligible Bay station has a valid reading at this time. Each San Francisco pressure record has 720 accepted six-minute readings, binned into 72 hourly means. |
| 09 UTC | Nominal cycle on the NOAA path and first time in the file. Each original 49-point subsample matches hours 0–48 to within 7.04 seconds, consistent with binary32 days. Hour zero is omitted. |
| 09:33 or 09:34 | Model-start time in the agency file history. The time units declare UTC for valid time. The history text does not explicitly label its time zone or release time. |
| 10 UTC onward | Measurement targets for the following 48 hours. No earlier pressure measurement or level is replaced by a forecast-hour observation. |

A sensor average can extend beyond the minute in its label. Repeating with levels and pressure ending at 07 UTC and 04 UTC gives 4.12 and 4.14 cm respectively. The corresponding SFBOFS figure is 7.19 cm in both. Removing the 00 UTC GEFS analysis from interpolation and holding the first **forecast** field backward for two hours changes the centered score from 4.103 to 4.102 cm. There was no later analysis in the replay. These [extra tests](shelf-cycle-clocks-plan.md) followed the initial scores.

These results deserve a later blind test. In the [separate December 2024 archive](../bay_strait_20261229/archive.md) the 56-term tide without a weather correction lost three of the seven gauge comparisons. This earlier experiment cannot reverse the later record.

## Fourteen days against published tide tables

Here the unit is **absolute** water-level RMSE in centimetres. NOAA publishes tidal harmonics for the whole period at these gauges. Their original publication date was not established. The adjusted variants are our reconstructions on those same harmonics, so we can see how much of the apparent advantage comes from updating the recent level.

| Station | Published tide | With recent level | With level and weather | Local tide with weather |
| --- | ---: | ---: | ---: | ---: |
| Point Reyes | 8.74 | 6.57 | 5.85 | 6.28 |
| San Francisco | 7.78 | 6.37 | 5.62 | 5.63 |
| Alameda | 7.74 | 6.82 | 6.10 | 5.94 |
| Richmond | 8.20 | 6.69 | 6.19 | 6.00 |
| Redwood City | 8.24 | 7.74 | 7.16 | 6.71 |
| Martinez | 9.07 | 7.94 | 7.30 | 6.56 |
| Port Chicago | 9.51 | 8.61 | 8.06 | 7.28 |
| Arena Cove | 8.91 | 7.51 | 6.52 | 7.16 |
| Monterey | 7.28 | 5.78 | 5.12 | 5.16 |
| Port San Luis | 6.41 | 5.93 | 5.49 | 5.42 |

The weighted local tide finished ahead of the unmodified tide and the tide with just the recent measurement at every station. Given both the same recent offset procedure and the same atmospheric correction, the local tide won **five of seven** Bay stations. The adjusted harmonic was closer at Point Reyes and San Francisco. The analogous coastal count was **one of three**. The adjusted harmonic was closer at Arena Cove and Monterey. Away from the Bay, a good source tide remains a valuable control.

The difference also depends on horizon. At Richmond the local predictor averaged 5.65 cm for the first 48 hours versus 4.66 cm for the adjusted harmonic on the main weather panel. Over 14 days that ranking reversed. Use [the horizon-specific scores](weather.md) for the question at hand.

[Bay comparisons](bay-primary.json) · [California coastal comparisons](coast-primary.json) · [Harmonic reference plan](shelf-reference-plan.md) · [Source identities](sources.json)
