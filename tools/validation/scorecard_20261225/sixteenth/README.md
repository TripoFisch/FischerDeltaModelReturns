# Sturgeon · Salt retention and offshore surge

Rotterdam’s peak moved back into the correct tide. Benicia flushed more salt after its main pulse but missed earlier pulses. At Keansburg, the new offshore calculation changed the crest by less than a centimetre. All three trials fell short of promotion.

## Decisions

| Scorecard row | What decided the result | Decision |
| --- | --- | --- |
| Amber · Rotterdam | Two February 2022 spikes raised the error in deep minus surface chloride by 0.061 mg/L overall. | Keep the 19-period replay. |
| Amber · Benicia | Deep error fell 39% overall. It rose 29% in the five-day flood test. | Keep the existing salt replay. |
| Amber · Hurricane Sandy | The crest was 33.2 cm low and 12 minutes early. The two bayside peaks remain in the wrong order. | Keep the existing storm model. |

The public scorecard remains **18 green, 8 amber and 0 red**. The comparison changes no live forecast. See the [promotion checks](protocol.md), [independent test record](selection.md) and [previous review](../fifteenth/README.md).

The tables compare each trial with its control at the same observation times. RMSE is root mean square error. MAE is mean absolute error. All times are UTC.

## Rotterdam · Clearing salt left from the previous tide

The last experimental replay placed the 2 February 2024 peak at 23:30 the night before, the first reading in the scoring window. We reduced extra mixing as the tide fell at Hoek van Holland. At Lekhaven, leftover deep chloride at the start of the window dropped from 278 to 229 mg/L. The incoming tide then produced a higher peak at 07:50. The measured peak was 673 mg/L at 08:10.

| Lekhaven measure | Existing replay | Trial |
| --- | ---: | ---: |
| 2 February 2024 peak | 114 mg/L | 248 mg/L |
| Timing of that peak | 30 min early | 20 min early |
| Six missed peaks later in February · MAE | 629 mg/L | 422 mg/L |
| 28 January-window tides · timing MAE | 96.8 min | 93.6 min |
| 27 independent tides · timing MAE | 79.6 min | 73.3 min |
| Independent peak height · MAE | 484 mg/L | 364 mg/L |
| Independent deep chloride · RMSE | 229.3 mg/L | 204.5 mg/L |
| All 342 tides · peak height MAE | 924 mg/L | 896 mg/L |
| All 342 tides · timing MAE | 96.5 min | 95.2 min |
| All 27 periods · deep RMSE | 618.8 mg/L | 614.4 mg/L |
| All 27 periods · deep minus upper RMSE | 414.749 mg/L | 414.809 mg/L |

The independent February 2022 record exposed a problem at the seven-metre sensor. On 5 and 7 February the middle layer thinned to about one centimetre and the lower interface rose past the sensor. On 7 February at 08:30, modeled deep chloride jumped from 279 to 1,737 mg/L in ten minutes. The measured deep value was 573 mg/L. The modeled vertical difference reached 1,457 mg/L against 165 measured. These jumps pushed the combined vertical error over the limit despite improvements at all three individual depths.

We also solved exchange across both interfaces together when the middle layer was thin. In a separate test on the original 25 periods, this reduced vertical error from 430 to 413 mg/L but increased deep error from 636 to 711 mg/L. It removed too much of the salt signal. This follow-up used no new validation records and had no role in selection.

## Benicia · The eastern sill and the bridge pocket

We tested whether westward flow across the surveyed eastern sill could exchange salt with the deeper water at the bridge. The trial limits exchange by the volume crossing the sill and the energy available to mix layers. The [USGS bridge instruments](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) measure conductivity. Flow directions here come from the simulation.

| Deep conductivity · µS/cm | Existing replay | Trial |
| --- | ---: | ---: |
| 10 February 2024 peak · 12,200 measured | 5,800 | 1,948 |
| 14 February at 15:00 · 10,500 measured | 6,743 | 9,291 |
| 14 February at 23:45 · 313 measured | 6,669 | 4,457 |
| Final six hours · RMSE | 3,098 | 2,220 |
| Final day · RMSE | 2,678 | 2,731 |
| Five days on ebb · RMSE | 2,060 | 2,982 |
| Five days on flood · RMSE | 1,408 | 1,500 |
| Five days combined · RMSE | 1,670 | 2,149 |
| All 19 periods · RMSE | 7,320 | 4,470 |

With the same restricted openings and no additional exchange, the last six hours scored 3,523 µS/cm. The new exchange brought that down to 2,220. But restricting all six crossings also left too little salt on 10–13 February. Restricting only the eastern crossings improved the ebb result while making late flushing worse. None of four full trials passed the flood checks. Both reserve periods remain unopened.

## Keansburg · How much surge reaches the inner bay

We let wind and pressure vary the incoming water level along the ocean boundary. We kept the Sandy Hook reconstruction and local shoreline physics fixed. On the finer outer grid the difference between the ends of the boundary ranged from −18.2 to +6.1 cm. At Keansburg the crest moved down by just 0.7 cm.

| Finest grid per storm | Existing shoreline | Trial |
| --- | ---: | ---: |
| Sandy crest · 4.206 m reported | 3.881 m | 3.874 m |
| Sandy peak time | 12 min early | 12 min early |
| South Amboy above Keansburg · observed 12 cm below | 22.8 cm | 22.8 cm |
| Sandy paired RMSE at Keansburg | 14.14 cm | 14.09 cm |
| Sandy paired RMSE at South Amboy | 17.74 cm | 17.79 cm |
| December 2022 paired RMSE at Keansburg | 6.35 cm | 6.50 cm |
| January 2024 paired RMSE at Keansburg | 8.47 cm | 8.53 cm |

We checked water levels from six temporary [USGS stations](https://apps.usgs.gov/fev/data-download-portal). Five had sustained readings around the local maximum. On the finer grid, both versions peaked 42 minutes early at one Brooklyn station, on time at Gowanus Canal, 24 minutes early at two Staten Island stations and 12 minutes late at a third. A single clock correction would move some peaks farther away. Only seven six-minute intervals cleared the recording limit at the New Jersey site. We cannot establish its peak timing from those intervals.

Only 201 of 421 Keansburg measurements were available. We checked the [published peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) separately. The [digitized plot](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) and two offshore wave records contributed no scores. Five of nine shoreline comparisons improved on paired error. None met all requirements.

## Reproduce the review

Run `python verify16.py` from this directory for the offline checks. See the [methods](methods.md), [input inventory](inputs.json), [decisions](evidence/decisions.json), [archived runs](evidence/) and [public scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release).
