# Sturgeon field checks · Salt fronts and shoreline surge

A smoother sensor reading reduced Rotterdam’s false chloride drop but weakened the peaks in a new December record. Benicia flushed more salt after the peak and still brought it back too soon. Local waves added only millimeters to the modeled crest at Keansburg.

## Decisions

| Scorecard | What changed | Decision |
| --- | --- | --- |
| Amber · Rotterdam | Deep chloride error improved in both independent periods. Peak error rose across their 28 tides. | Keep the [previous historical replay](../seventeenth/README.md). |
| Amber · Benicia | After the peak, deep error fell 37%. Surface error, ebb error and final-day bias increased. | Keep the existing replay. Leave the two new test periods unopened. |
| Amber · Keansburg | The finest grid still peaked 32.4 cm low. The model put the higher crest on the wrong side of the bay. | Keep the current storm model. |

The [scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release) stays at 18 green, 8 amber and 0 red. These are historical experiments. The forecast service is unchanged. Errors below are root mean square errors (RMSE) unless labeled otherwise. MAE means mean absolute error. All times are UTC.

## Rotterdam · What happens as the boundary passes the sensor?

At Lekhaven on 5 February 2022, the boundary between the two lower layers passed the sensor at 7 m. The previous model reconstructed chloride separately in each layer. The two estimates disagreed at their shared boundary. We joined them with a continuous transition that balances salt on both sides. All three instrument elevations and the simulated water and salt volumes stayed fixed.

| Chloride at Lekhaven | Previous | Trial |
| --- | ---: | ---: |
| 07:00 to 07:10 change · measured +68 mg/L | −716 | −62 |
| 04:00 to 10:00 deep RMSE · mg/L | 452 | 402 |
| Independent deep RMSE · mg/L | 674 | 650 |
| Independent peak MAE · mg/L | 755 | 776 |
| Independent timing MAE · minutes | 110.4 | 106.1 |
| 31 periods · deep RMSE · mg/L | 600.9 | 599.0 |
| 398 tides · peak MAE · mg/L | 864.3 | 864.9 |
| 398 tides · timing MAE · minutes | 93.0 | 91.3 |

The trial still predicted a fall while the gauge rose. It passed development on 370 tides. Only one of the first 40 dates qualified for independent testing. We [extended the search](extension.md) before scoring either period and kept the trial frozen. January 2018 peak MAE barely changed. In December 2018 it rose from 1,409 to 1,452 mg/L. The model already underestimated 13 of those 14 peaks. The next test should track how much salt arrives at the station before changing how a sensor reads it.

## Benicia · Where does the salt return?

At the western approach to the bridge the deep current can run inland while the total flow is still seaward. We tested the surveyed sill opening and switched off extra horizontal spreading during those opposing flows. On 14 February 2024, the trial peaked at 14:30, half an hour before the gauge. The comparison after the peak begins at the measured peak at 15:00 in both runs.

| Conductivity in µS/cm | Existing replay | Opposing-flow trial |
| --- | ---: | ---: |
| 19 periods · deep RMSE | 7,320 | 4,753 |
| 19 periods · upper RMSE | 5,364 | 5,701 |
| Final five days · ebb RMSE | 2,060 | 2,123 |
| Final five days · flood RMSE | 1,408 | 1,306 |
| Daily peak · measured 10,500 | 6,796 | 9,115 |
| 15:00 to 23:45 RMSE | 2,815 | 1,787 |
| Last six hours RMSE | 3,098 | 1,864 |
| Final day RMSE | 2,124 | 1,677 |
| Final day mean bias | +522 | +1,105 |
| 23:45 · measured 313 | 6,669 | 3,461 |

The trial brought in too much salt before noon. At noon it predicted 5,713 against 2,760 measured. At 22:00 the modeled bottom flow was already moving inland at 1,078 m³/s while total flow was still 947 m³/s seaward. The trial more than doubled its predicted conductivity between 22:00 and 23:45. The gauge rose from 288 to just 313. A separate test routing exchange through the middle layer still missed all three checks. The timing of the salt supply west of the sill is the next uncertainty to resolve.

## Keansburg · How much of the missing surge comes from the shoreline?

We repeated the four offshore simulations and nine local controls. At the shoreline, the wave calculation now tests each patch of flooded ground within a cell. A second experiment treats incoming and locally generated waves as separate energy sources subject to a shared breaking limit. Both use the same offshore forcing. The [previous routing experiment](../seventeenth/README.md) around Staten Island remains separate.

| Sandy at Keansburg | Result |
| --- | ---: |
| Published USGS crest | 4.206 m |
| Finest grid · previous crest | 3.881 m |
| Finest grid · flooded ground | 3.882 m |
| Finest grid · flooded ground and separate waves | 3.885 m |
| Crest increase across five grids · flooded ground | 0.9 to 2.6 mm |
| Total increase with separate waves | 3.2 to 5.6 mm |
| Peak timing on five grids · flooded ground | 12 minutes early |
| Digital samples available | 201 of 421 |

The [USGS crest](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) was checked separately. None of the 220 missing digital samples was filled. South Amboy peaked about 23 cm above Keansburg in the finest trial. The measured peaks put South Amboy about 12 cm lower. December 2022 was 18 minutes early on both local grids. January 2024 was about 15 cm high. These tests leave most of the cross-bay error unexplained. Compare water levels and the survey datum along the approach to the gauge before adding more wave forcing.

## Reproduce the review

Run `python verify18.py` here to recalculate the decisions from the archived results. The [protocol](protocol.md), [selection record](selection.md), [methods](methods.md), [input hashes](inputs.json), [run list](experiments.json) and [results](evidence/decisions.json) document all trials and checks.
