# Sturgeon · Salt layers and surge around Staten Island

Rotterdam’s new replay passed both independent periods. Benicia came closer to the salt peak but held too much salt afterward. Opening the channels around Staten Island improved the surge timing at Bergen Point and left Keansburg’s peak too low.

## Decisions

| Scorecard row | What changed | Decision |
| --- | --- | --- |
| Amber · Rotterdam | On 28 new tides, average peak timing error fell from 128 to 58 minutes. All 28 peaks were still low. | Promote the 29-period historical replay. |
| Amber · Benicia | The main peak came within 59 µS/cm of the observed maximum. The final day’s mean bias rose from +522 to +1,615 µS/cm. | Keep the existing salt replay. |
| Amber · Hurricane Sandy | At Keansburg, paired error improved in all nine comparisons. Only one met every requirement. | Keep the existing storm model. |

The [scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release) remains **18 green, 8 amber and 0 red**. Live forecasts are unchanged. The Rotterdam row also covers Lake 658 whitefish recovery, which remains unresolved. See the [promotion checks](protocol.md), [selection record](selection.md) and [previous review](../sixteenth/README.md).

RMSE means root mean square error. MAE means mean absolute error. The comparisons use the same observations and times for both runs. Times are UTC.

## Rotterdam · Keeping the middle layer open

At Lekhaven the model sometimes squeezed the middle layer down to millimetres. During a returning salt intrusion we let the adjoining layers supply water and salt to rebuild it. In the February 2022 record the middle layer was thinner than 5 cm at 51 of 1,152 samples in the previous replay, 68 in the failed ebb experiment and six in the promoted replay.

| Lekhaven measure | Previous replay | Promoted replay |
| --- | ---: | ---: |
| November 2024 · independent deep RMSE | 428.2 mg/L | 292.5 mg/L |
| February 2025 · independent deep RMSE | 230.2 mg/L | 155.3 mg/L |
| 28 independent tides · peak MAE | 669.0 mg/L | 569.4 mg/L |
| 28 independent tides · timing MAE | 128.2 min | 57.5 min |
| 370 tides · peak MAE | 905.2 mg/L | 872.6 mg/L |
| 370 tides · timing MAE | 98.9 min | 91.7 min |
| 29 periods · deep RMSE | 603.8 mg/L | 595.4 mg/L |
| 29 periods · middle RMSE | 533.7 mg/L | 526.9 mg/L |
| 29 periods · upper RMSE | 460.3 mg/L | 456.3 mg/L |
| Deep minus upper RMSE | 404.039 mg/L | 403.993 mg/L |

At 08:30 on 7 February 2022 the measured deep minus upper difference was 165 mg/L. The failed ebb experiment produced 1,457 mg/L. The new replay produced 141 mg/L. At 07:00 on 5 February the same figures were 90, 1,189 and 977 mg/L. The previous preferred replay gave zero at both times. It missed the second event but was closer on the first.

The overall improvement between depths is small. That error rose in February 2022 and November 2024. On the new tides the average predicted peak reached just 404 mg/L against 974 measured. The next check should follow salt from the bottom layer to the seven-metre sensor during the remaining spike.

## Benicia · How much salt crosses the western sill

Restricting all three western crossings to their narrowest surveyed widths left too little salt for the earlier pulses. We tested a restriction below 11 m at the third crossing and mixed incoming water into the deeper pocket at the bridge. The model carried 48 million m³ east in the deep layer there on 14 February, compared with 32 million under the three restrictions and 66 million in the existing replay.

| Conductivity in µS/cm | Existing replay | Western sill trial |
| --- | ---: | ---: |
| 10–13 February 2024 · daily peak MAE | 5,130 | 5,005 |
| 14 February · maximum, measured 10,500 | 6,796 | 10,441 |
| At the measured peak at 15:00 | 6,743 | 10,240 |
| At 23:45, measured 313 | 6,669 | 5,396 |
| Last six hours · deep RMSE | 3,098 | 2,812 |
| Last day · deep mean, measured 2,156 | 2,678 | 3,772 |
| Last day · deep bias | +522 | +1,615 |
| Last day · deep RMSE | 2,124 | 2,144 |
| Five days · deep RMSE | 1,670 | 1,723 |
| Five days · ebb / flood RMSE | 2,060 / 1,408 | 2,082 / 1,489 |
| 19 periods · deep RMSE | 7,320 | 4,843 |
| 19 periods · upper RMSE | 5,364 | 5,919 |

The trial peaked 30 minutes early. Between 06:00 and noon, deep conductivity averaged 1,756 µS/cm against 342 measured. It passed the earlier pulse check but still carried over 17 times the measured salt signal at the last sample. Extending the restriction upward to 5 m cut late error to 2,432 µS/cm and made the earlier peaks worse. None of seven full trials qualified. We left both reserve periods unopened.

## Keansburg · Following the surge around Staten Island

The original terrain interrupted the western route at low water. We tested a [NOAA elevation grid](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NCEI_ninth_Topobathy_2014_8483/northeast_sandy/ncei19_n40x75_w074x25_2015v1.tif) and connected the deep portions of Arthur Kill and Kill Van Kull using the existing channel sections. This is a routing experiment. The grid dates from 2015 and some sections are approximate.

| Finest grid for each event | Existing model | Island trial |
| --- | ---: | ---: |
| Bergen Point · peak delay | 210 min | 36 min |
| Bergen Point · centred RMSE | 1.086 m | 0.320 m |
| Keansburg · Sandy crest, reported 4.206 m | 3.881 m | 3.859 m |
| Keansburg · crest time | 12 min early | 12 min early |
| South Amboy above Keansburg · observed 12 cm below | 22.8 cm | 20.7 cm |
| Sandy · Keansburg paired RMSE | 14.14 cm | 14.05 cm |
| Sandy · South Amboy paired RMSE | 17.74 cm | 18.60 cm |
| December 2022 · Keansburg paired RMSE | 6.35 cm | 5.98 cm |
| January 2024 · Keansburg paired RMSE | 8.47 cm | 7.66 cm |

At [Bergen Point](https://tidesandcurrents.noaa.gov/stationhome.html?id=8519483), all 421 readings were available. Each series uses its own mean because the gauge and terrain use different height references. On the coarser grid the crest arrived 42 minutes late with both channels connected, 78 minutes late with only the NOAA grid and 264 minutes late with only the eastern terrain change.

Keansburg has only 201 of 421 readings. We checked the [published crest](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) separately. The trial was 34.7 cm low and still put the higher crest at South Amboy. Only one December grid passed. January’s crest was over 11 cm high on both grids. The next question is how the local shoreline and gate transmit the surge into Keansburg.

## Reproduce the review

Run `python verify17.py` from this directory to check the saved decisions. See the [methods](methods.md), [input inventory](inputs.json), [decisions](evidence/decisions.json) and [archived runs](evidence/).
