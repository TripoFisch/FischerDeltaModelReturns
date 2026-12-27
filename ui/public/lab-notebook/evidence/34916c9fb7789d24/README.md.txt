# Sturgeon · River flow, sill depths and breaking waves · 25 December 2026

Rotterdam recovered salt sooner as high flow eased. At Benicia a surveyed sill let the model reverse the deep current, but the main salt pulse became too weak. At Keansburg local wave setup explained only 1.8 cm of a 34 cm shortfall. None of the three changes passed every promotion check.

## Decisions

| Scorecard row | What changed in the trial | Decision |
| --- | --- | --- |
| Amber · Rotterdam | February deep chloride error fell by 15%. The difference between deep and surface readings got worse. | Keep the previous 19-period replay. |
| Amber · Benicia | Late error fell by 66%. Conductivity at the main peak fell to 32% of the measurement. | Keep the previous salt replay. |
| Amber · Hurricane Sandy | Local setup raised the modeled peak to 3.881 m. The two stations still peak in the wrong height order. | Keep the current storm model. |

The scorecard remains at **18 green, 8 amber and 0 red**. These historical tests leave live forecasts unchanged. We set the [promotion checks](protocol.md) before running the trials. The [selection record](selection.md) explains why both sets of reserved observations remain unopened.

Errors are root mean square errors (RMSE) unless marked mean absolute error (MAE). Each comparison uses the same observation times in the two simulations. All times are UTC. The [previous review](../thirteenth/README.md) describes the controls.

## Rotterdam · Freshwater recedes

The old rule selected a single mixing length for ten days from the first two days of observations. In February 2024, salinity at the mouth rose as the river level difference fell. The trial adjusted mixing gradually using the latest four tides at Hoek van Holland. Its mixing length rose from 55 to 440 m, allowing salt to return upriver.

| Lekhaven measure | Previous replay | Trial |
| --- | ---: | ---: |
| February deep chloride · mg/L | 249.51 | 213.06 |
| February peak MAE · mg/L | 422.4 | 339.9 |
| February timing MAE · minutes | 62.3 | 49.2 |
| February deep minus surface · mg/L | 85.7 | 125.9 |
| Deep chloride over 23 periods · mg/L | 665.31 | 664.71 |
| Deep minus surface over 23 periods · mg/L | 447.55 | 447.96 |
| Peak MAE over 287 tides · mg/L | 1,010.5 | 1,006.6 |
| Timing MAE over 287 tides · minutes | 98.01 | 98.08 |

February beat both controls, including the earlier 213.85 mg/L result. But the model returned too much salt near the bed relative to the surface late in the period. The timing penalty adds up to 20 minutes of absolute error over 287 tides. Both regressions count under the agreed checks. All 76 comparisons on the original 19 periods still beat the original benchmark. Timing on the five complete tides after the barriers reopened held at 124 minutes.

The next test should trace the returning salt at multiple depths between the mouth and Lekhaven, especially during the final two days of February’s replay. That would help separate a delayed front from a front that arrives concentrated near the bed.

## Benicia · Sills on both sides of the bridge

We sampled 140 transects from the [NOAA CUDEM survey grid](https://chs.coast.noaa.gov/htdata/raster2/elevation/NCEI_ninth_Topobathy_2014_8483/CA/index.html). The model now has an optional control for shallower ground between cell centres. In the trial it restricts flow while preserving water stored in the deeper sections. At 16:30 on 14 February 2024, the modeled deep current west of the bridge changed from 0.031 m/s inland to 0.038 m/s seaward. The [USGS bridge observations](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) measure conductivity. They cannot establish the direction of the current.

| Deep conductivity · µS/cm | Previous replay | Trial |
| --- | ---: | ---: |
| At 15:00 · 10,500 observed | 6,743 | 3,377 |
| At 23:45 · 313 observed | 6,669 | 2,797 |
| Error over the last six hours | 3,098 | 1,068 |
| Ebb error over the final five days | 2,060 | 2,373 |
| Flood error over the final five days | 1,408 | 1,618 |
| Final five days | 1,670 | 1,921 |
| All 19 periods | 7,320 | 7,522 |

The seaward flow lasted five samples, from 15:45 through 16:45. The main salt pulse was already too small before this reversal. Both the full sill trial and the version restricted to the bridge approach failed the five-day comparison. The next step is to measure how much of each deep layer is actually connected through the narrowest cross section. A single crest elevation cannot represent multiple openings across the channel.

## Raritan Bay · Wave setup at Keansburg

The previous shoreline simulation received water levels from the outer bay. We now also pass the incident wave energy into the smaller grid and calculate the effect of breaking waves there. Both grids use the same winds and offshore data. No gauge correction is added at the shore.

| Storm and measure | Without local setup | With local setup |
| --- | ---: | ---: |
| Sandy peak · m NAVD88 | 3.864 | 3.881 |
| Sandy shortfall · cm | 34.3 | 32.5 |
| Sandy peak timing · minutes early | 12 | 12 |
| South Amboy above Keansburg · cm | 24.6 | 22.8 |
| Sandy paired RMSE · cm | 14.19 | 14.14 |
| December 2022 paired RMSE · cm | 6.38 | 6.35 |
| January 2024 paired RMSE · cm | 8.47 | 8.47 |

The [published storm tide](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) at Keansburg was 4.206 m, about 12 cm higher than South Amboy. The trial still puts South Amboy higher. Only 201 of 421 digital readings are available at Keansburg. The reported peak is checked separately. We excluded the [plotted curve](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) from all scores.

All nine paired errors improved slightly. None passed every check. December peaked 18 minutes early and January was 15 cm high. Changing the breaking limit moved Sandy’s modeled peak by less than 2 mm. The larger uncertainty is how the surge reaches the southern shore before breaking waves act. Compare simultaneous readings on both sides of the bay and check the 2012 tide-gate configuration before increasing the wave contribution.

## Reproduce the review

See the [methods](methods.md), [input inventory](inputs.json), [full scores](evidence/decisions.json) and [archived runs](evidence/). The decisions can be checked offline with `python verify14.py`. The [public scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release) reports these three comparisons.
