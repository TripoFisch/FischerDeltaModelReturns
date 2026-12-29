# Alviso temperatures beyond summer

**What did the water actually do?** Across Alviso Slough and the A8 feeder, holding the last temperature missed by 2.60°C over two weeks. A local daily and tidal cycle with a fading starting offset missed by 2.48°C. Keeping that offset longer lowered the pooled error to 2.32°C. The improvement failed the individual forecast check. A later weather-assisted comparison reached 2.16°C with an important spring loss. None of these tests changes the operational model.

## Where the forecasts failed

The forecasts starting 15 November missed a sustained cooling at both instruments. For example the local 48-hour method at the feeder averaged 3.70°C too warm. The longer offset helped in March but hurt the feeder on 29 March, where the error rose from 1.45 to 1.66°C. Extending a recent slope performed worse. Treating the two thermometers as coupled reservoirs helped the pooled water temperature while making the difference between the two sites harder to predict.

The error of the 48-hour method breaks down into a 2.439°C contribution from daily means and 0.420°C inside days. Their **squares** add to total squared error. That leaves the large seasonal temperature shift as the clearest unresolved mechanism.

| Method | November | March | Both | Days 8–14 |
| --- | ---: | ---: | ---: | ---: |
| Hold last reading | 3.015 | 2.094 | 2.595 | 3.009 |
| Last day mean | 3.014 | 2.102 | 2.598 | 2.986 |
| Repeat the last day | 3.011 | 2.116 | 2.602 | 2.994 |
| Fit daily and tidal cycles only | 3.111 | 2.070 | 2.642 | 2.570 |
| Add starting offset, 48 h decay | 3.063 | 1.697 | 2.475 | 2.566 |
| Add starting offset, 168 h decay | 2.995 | 1.353 | 2.323 | 2.524 |
| Continue recent slope for a limited time | 3.289 | 2.792 | 3.051 | 3.560 |
| Couple the two sites | 2.995 | 1.354 | 2.323 | 2.523 |
| Earlier weather method, fortnight reference | 3.062 | 1.476 | 2.403 | 2.509 |
| Weather, fast and slow response | 2.608 | 1.758 | 2.223 | 2.443 |
| Weather, short response only | 2.523 | 1.722 | 2.160 | 2.357 |

All entries are root mean square error in °C, weighted by valid 15-minute temperatures. Both stations were eligible in all four forecasts. There were 5,344 target readings in autumn and 5,355 in spring. The two instruments share the same weather and the same tidal system. These are four historical launch dates. The eight site forecasts and thousands of readings do not represent independent weather events.

## Which data were available?

A 14-day lookback preceded each midnight UTC start on 15 and 29 November 2016 and 15 and 29 March 2017. The [USGS receipts](water.json) and [quality ledger](clock.json) identify the instruments and sampling clocks. The final prelaunch reading was 15 minutes old throughout. Observations were approved when retrieved. The time at which each would actually have been available is unknown. These are later reconstructions, with no comparison to an issued agency water-temperature forecast.

The weather rows include the **supplemental** [Wednesday check](review.json). The [original comparison](report.json) could use November weather only. The March 15 Days 10–16 request returned HTTP 404. The collector stopped there as specified, leaving March 29 unrequested. Both dates were Wednesdays. The [NOAA plan](https://ufs.epic-dev.noaa.gov/wp-content/uploads/2025/05/Copy-of-Copy-of-GEFSv12-Project-Plan-Draft-v0.0.pdf#page=33) describes a longer reforecast on Wednesdays. We registered a separate [retrieval check](seasons-wednesday-plan.md), verified the control-member clocks in the longer files and scored only through day 14. The March station-only results and all November scores stayed identical. No observed future weather was supplied to the model. Those forecast files were generated years after the dates they describe.

## Warm and cold exposure

The short response reduced the absolute error in cumulative cold exposure from 2,072 to 1,997 degree-hours across the eight launches. That is still a large miss. The error in the hottest tenth of measurements worsened from 1.93 to 2.09°C. Spring week-two error rose by 0.55°C against the local 48-hour filter. None of these periods exceeded the 24°C comparison threshold. No biological safety inference follows. Degree-hours here refer to the area above or below each site's recent temperature thresholds and do not measure fish injury.

## Evidence

The [summer study](../bay_alviso_20261229/README.md) identifies the probes and operating context. [Autumn](autumn.json), [original spring](spring.json) and [supplemental spring](repeated.json) preserve the full scores, including failed trials. [Input identities](sources.json), [arithmetic checks](checks.txt) and [replay instructions](reproduce.md) describe how to inspect and reproduce them.
