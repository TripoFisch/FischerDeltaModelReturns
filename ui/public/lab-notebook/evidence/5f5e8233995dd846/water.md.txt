# What reaches the Bay from the Delta?

The Sacramento river gauge near Freeport measures a large input. The water that reaches the Bay also depends on the San Joaquin, Yolo, other inflows, export pumps and net water use in the channels. A gauge can agree very closely with the first quantity and be hundreds of cubic metres per second away from the second.

## Check the source before changing the tide model

The [measurement rules](support.md) preserve how the agencies define each series. DWR's Dayflow index is a revised daily water account. It does not measure the tide at the freshwater boundary. [All 1,004 eligible calendar days](outflow-audit.json) closed to within 1 ft³/s under the stated rounding check, all with positive estimated net outflow. None of the six approved USGS extracts establishes what a forecaster could download that day. The last modification timestamps for the 24,851 recorded sample rows were at least 331 days after observation. Five rows repeat across source boundaries. Those timestamps say when records were updated, not when they first became available.

On [258 paired days](outflow-comparison.json) through 14 September 2024 the daily Freeport rate differed from Dayflow's Sacramento term by just 3.75 m³/s in mean absolute terms. The same calculation against net outflow missed by 268.38 m³/s. That is 30.74% of the mean absolute outflow. A three-day trailing average still missed by 268.43 m³/s on 256 days. Replacing fixed Pacific standard days with civil days left the rounded conclusion unchanged. No single observed point failure is needed to explain this pattern.

## Where the difference comes from

On the lowest 65 days the gauge averaged 537 m³/s while net outflow averaged 207 m³/s. Exports removed 274 m³/s and channel depletion removed another 107 m³/s. The other inflows replaced only part of that water. On the highest 65 days, Freeport averaged 1,530 m³/s while outflow averaged 1,963. Yolo and the San Joaquin supplied another 279 and 186 m³/s respectively. The reported depletion term then contributed a net **positive** 57 m³/s to outflow. Signs matter.

The table reports mean absolute difference as a percentage of mean absolute Dayflow outflow in each group. All values use the fixed Pacific standard clock. Each row adds to the preceding one. The last column repeats the whole calculation using the previous day's non-Freeport components.

| Components | All | Low | High | Low with delayed inputs |
| --- | ---: | ---: | ---: | ---: |
| Freeport alone | 30.74 | 158.95 | 22.06 | 158.95 |
| Add San Joaquin | 26.20 | 176.73 | 12.75 | 176.70 |
| Add Yolo | 22.17 | 177.82 | 4.89 | 177.80 |
| Add remaining inflows | 25.07 | 183.51 | 6.61 | 183.52 |
| Remove exports | 9.61 | 51.32 | 3.85 | 53.19 |
| Subtract signed channel depletion | 0.43 | 1.56 | 0.19 | 7.46 |

The full calculation replaces just one component of Dayflow with a nearby gauge. This is an accounting cross-check. No partial combination passed both clocks, both ages and every flow group. See the [complete comparison](budget-daily.json) and [paired differences](budget-errors.npz).

## Can yesterday's pattern predict the next fortnight?

The [issue experiment](shoal-recession-plan.md) assumes a complete daily account at the end of the reporting day and repeats with delays. Every issue has 28 days of uninterrupted history and all 14 following days. Calendar 2023 can use the start of 2024. The intervening gap after 2021 is never filled. For the analogue method each of the five earlier trajectories had to finish before the seven recent matching days began. Four early 2021 launches had too few such cases and fell back to holding steady on the zero-delay panel.

The table gives root mean square error in m³/s over all 14 target days together. ‘Hold managed’ carries the latest export and depletion rates while other components follow their separate damped trends.

| Calendar | Starts | Hold latest | Net trend | Component trends | Hold managed | Five earlier cases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 | 324 | 261.3 | 335.4 | 327.5 | 319.5 | 278.1 |
| 2023 | 338 | 490.9 | 487.9 | 485.8 | 484.2 | 466.9 |
| 2024 through September | 260 | 349.7 | 396.2 | 404.1 | 403.3 | 657.9 |

Earlier cases looked promising in 2023 despite eight wrong-sign target days. In 2024 they beat holding steady on only 57 of 260 starts. With a two-day delay the 2024 comparison deteriorated to 761.8 versus 389.1 m³/s. No candidate survived the complete [age and calendar checks](supply.json). These scores describe the predictability of a published water balance under hypothetical timing. They cannot validate the river discharge used by an issued forecast, the instantaneous currents at Chipps Island or a revision to the public model.
