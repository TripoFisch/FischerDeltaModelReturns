# Sturgeon · Returning salt and cross-bay surge

Rotterdam’s six missed peaks came closer to the measurements. Benicia’s main salt pulse improved, then the model held salt too long. At Keansburg, changing the gate operation had little effect on the downstream peak. None of the three trials met every promotion requirement.

## Decisions

| Scorecard row | Trial result | Decision |
| --- | --- | --- |
| Amber · Rotterdam | The six peaks improved. In two independent periods the model missed the timing by an additional 17 minutes on average. | Keep the previous 19-period replay. |
| Amber · Benicia | Deep error fell 22% over 19 periods. Error rose 14% in the six hours after 18:00 UTC. | Keep the previous salt replay. |
| Amber · Hurricane Sandy | Sandy’s peak moved six minutes closer to the recorded time. It remained 32.3 cm low. | Keep the current storm model. |

The scorecard stays at **18 green, 8 amber and 0 red**. Live forecasts are unchanged. We committed the [promotion checks](protocol.md) before the tests and [froze the Rotterdam choice](selection.md) before downloading the independent records.

The comparisons use identical observation times. Error means root mean square error (RMSE) unless labelled mean absolute error (MAE). All times are UTC. The [previous review](../fourteenth/README.md) describes the starting points.

## Rotterdam · The salt front still arrives at the wrong time

We tracked chloride at 18 sections from Hoek van Holland through the channel network. The returning salt signal weakened before reaching Lekhaven. The trial intensified longitudinal dispersion and vertical mixing as salt returned to the river mouth after high flow. The rule uses conditions at the mouth. It never uses the observed peaks at Lekhaven.

| Lekhaven measure | Previous replay | Trial |
| --- | ---: | ---: |
| Six missed peaks, 20–22 February 2024 · MAE | 629 mg/L | 436 mg/L |
| Largest of those six · 1,135 mg/L measured | 70 mg/L | 533 mg/L |
| Following tide · 1,499 mg/L measured | 72 mg/L | 767 mg/L |
| February deep chloride · RMSE | 250 mg/L | 136 mg/L |
| Independent deep chloride · RMSE | 173.34 mg/L | 139.16 mg/L |
| Independent peak height · MAE | 467 mg/L | 403 mg/L |
| Independent peak timing · MAE | 96.8 min | 113.6 min |
| All 315 peak heights · MAE | 962 mg/L | 940 mg/L |
| All 315 peak times · MAE | 97.9 min | 98.9 min |

All six improved, but even the strongest was less than half the measurement. The trial kept all 76 wins against the original model. It passed the 23 development periods and missed the combined timing requirement when we added 28 independent tides. Almost all the independent deep-water gain came from the later January window.

One tide explains the timing setback. The measured maximum was at 08:10 on 2 February 2024. The previous model peaked 30 minutes early. The trial picked the opening sample of that window at 23:30 the night before, 520 minutes early. The next test should track how much salt remains from the previous tide when the new flood begins. We kept every tide in the score.

## Benicia · A stronger pulse followed by slow flushing

We used the [NOAA elevation grid](https://chs.coast.noaa.gov/htdata/raster2/elevation/NCEI_ninth_Topobathy_2014_8483/CA/index.html) to estimate the width available to each layer at six crossings. The solver can restrict conveyance without removing the water and salt held behind each sill. The table shows the best pooled deep result, using the narrowest connected width at each depth.

| Deep conductivity · µS/cm | Previous replay | Trial |
| --- | ---: | ---: |
| At 15:00 on 14 February 2024 · 10,500 measured | 6,743 | 9,443 |
| At 23:45 · 313 measured | 6,669 | 5,561 |
| Final six hours · RMSE | 3,098 | 3,523 |
| Ebb over final five days · RMSE | 2,060 | 2,967 |
| Flood over final five days · RMSE | 1,408 | 1,751 |
| Final five days · RMSE | 1,670 | 2,261 |
| All 19 periods · RMSE | 7,320 | 5,697 |

A second width estimate reached 10,601 µS/cm at the observed crest but ended the day at 8,367. The last reading alone hides how long the water stayed salty. Both trials failed the late flushing checks. We left the two reserved observation windows unopened.

The modeled deep flow across the eastern sill was almost blocked while water still entered from the west. At 16:30 the western deep flow was about 84 m³/s inland while just 7 m³/s entered from the east. The next test should resolve exchange between the shallow passage and the deeper pocket at the bridge. The [USGS bridge sensors](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) measure conductivity, so the direction of the current remains a model diagnostic.

## Keansburg · The tide gate explains little of the peak shortfall

We opened the shoreline grid to modeled surge from both sides, included the parent atmospheric pressure gradient for Sandy and simulated a 30-foot gate. The [state description](https://dep.nj.gov/wlm/drec/ce/oandm/) and [inlet study](https://www.mdpi.com/2077-1312/8/11/865) support the dimensions and an approximate operating rule. We lack a complete operating log. Open, closed and stage-triggered cases are scenarios.

| Finest grid per storm | Previous shoreline | Trial |
| --- | ---: | ---: |
| Sandy crest at Keansburg · 4.206 m recorded | 3.881 m | 3.883 m |
| Sandy peak time | 12 min early | 6 min early |
| South Amboy above Keansburg · observed 12 cm below | 22.8 cm | 22.6 cm |
| Sandy paired RMSE | 14.14 cm | 14.00 cm |
| December 2022 paired RMSE | 6.35 cm | 6.35 cm |
| January 2024 paired RMSE | 8.47 cm | 8.45 cm |

At the finest resolution, the open and shut cases differed by about half a millimeter at the downstream crest. That says little about flooding behind the gate. The modeled peak still has the wrong height relative to South Amboy. December peaked 18 minutes early and January was about 15 cm high. Four of nine paired errors improved. No configuration passed all checks.

Only 201 of 421 Keansburg readings were available during Sandy. The two gauges shared just one usable six-minute timestamp under the comparison masks. We compared the [reported peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) separately. The [plotted curve](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) contributed no scores. The next useful evidence is a simultaneous record between the outer bay and the inlet, including the crest.

## Reproduce the review

See the [methods](methods.md), [input inventory](inputs.json), [full scores](evidence/decisions.json) and [archived runs](evidence/). Run `python verify15.py` offline from this directory. The [public scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release) summarizes the three comparisons.
