# What the tests measure

## Physical explanation and controls

The CDEC sensor catalogue lists [TFB 20](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=TFB) and [TAB 272](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=TAB) from August 27, 2021 and [ORF 20](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=ORF) from December 26, 2019. A controlled test on the originally considered summers of 2018 through 2020 was impossible with these inputs. The 2022–24 winter dates and 2022 summer check were sealed before acquiring them. California DWR is the source of all new observations.

THA 85 is the total. The low-flow path is TFB plus ORF. TAB supplies volume in acre-feet per hour. Keep raw values and clocks, including zero, and exclude missing and negative discharge from scoring. The earlier six-hour experiment and the independent test share the exact forecast and weekly resampling routines. In each source interval blank status is neither proof of correct operation nor assurance that the reading was available immediately. These are causal historical reconstructions using archived data. They are not matched comparisons with an issued external model.

Forecast skill against local persistence and skill against the earlier model are separate. On 7,256 winter 2024 pairs the mean absolute error was 4.042 for holding, 2.636 for the previous release model and 2.497 m³/s with the spread. A three-hour change is replaced only for the contribution arriving from farther upriver. A timing change can alter the apparent height of a pulse, even with the same released volume.

## Coverage and transfer

The tables retain missing observations. For winter 2024, 1,246 distinct forecast target hours supported 7,256 short-lead pairs. The smaller common input set raised this to 7,381 pairs with errors of 6.885 versus 6.608. Over eight complete weeks, leaving any single week out kept the comparison favorable. The change in RMSE ranged from −0.381 to −0.023. The 95% paired week-resampling interval was −0.924 to −0.008 m³/s. These are sampling sensitivities on overlapping issues. They omit measurement and release uncertainty. Each full daily experiment has just three complete two-week launch blocks.

At 12 hours winter 2024 error fell from 19.72 to 19.58 m³/s. Day 14 error moved only from 158.46 to 158.45, versus 158.54 for holding. On winter 2022 day 14 the comparison worsened from 48.21 to 48.24. In summer 2022 even the improved six-hour error left mean absolute error at 0.783 versus 0.720 when holding. The frozen model therefore fails the full set of criteria.

## Exploratory mechanisms

The distributed wave calculation uses the old 104-measurement area fit for the extra path. Each step propagates once, with a fallback at low rates. Its parameters describe a different reach. This is a physical hypothesis only. At the 2024 winter one-hour cutoff, 19,240 of 22,480 overlapping low-flow intervals required fallback. Neither earlier winter had a full 16-hour history entirely inside the supported rating range. The two-path variable-delay model caught 161 changes in winter 2024, versus 239 for the fixed low-flow spread, even though false calls fell from 47 to 24. The high-risk trial therefore fails.

The local release was reported as zero March 1 at 20 UTC through March 2 at 18 UTC, 2023. Gridley flow and both outlet reports remained positive. A three-hour transfer of the sum scored 3.45 versus 27.49 m³/s for the zero total. A separate post-comparison trial substituted the sum only when both paths were positive. Its six-hour error fell to 0.69, with zero false changes. Carrying the last consistent release instead gave 0.72. Holding the local gauge over the disagreement gave 0.70. These proposals cannot distinguish genuine closure from delayed outlet reports. No synthetic or measured perturbation changes the raw evidence.

Suppressing change forecasts below the existing threshold tied holding in quiet winter 2023. It raised error from 6.64 to 7.31 in winter 2024. Suppressing changes below twice the rescaled median absolute deviation of the previous 24 hourly differences preserved more small changes. It reduced summer 2022 error to 1.51 with mean absolute error 0.692, but still lost to holding in winter 2023 and lost three detections in summer 2023. These post-comparison trials are development checks only.
