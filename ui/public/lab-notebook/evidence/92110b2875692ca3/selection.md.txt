# Selection and independent checks

The starting point was dda089349ad98e9a3ac10aa9e05212252dac4127. We committed the [protocol](protocol.md) and the [ordered plan](plan.json) at 4480f039aebaa99cae42e1c6d711e0ceddc71b05. A trial has to pass every applicable comparison against the previous accepted replay. A short pilot cannot qualify. The [manifest](experiments.json) lists all runs, including unsuccessful ones.

## Rotterdam

We screened 24 variants on five previously observed periods. Only these five had strong returning plume conditions in the pilot set. We ran three variants across all 27 development periods. The remaining 21 were exploratory. The ranking uses pooled lower chloride RMSE first, then peak MAE. No missing sample or tide was dropped to improve a score.

| Replay | Deep RMSE in mg/L | Peak MAE in mg/L | Timing MAE in minutes | Development decision |
| --- | ---: | ---: | ---: | --- |
| Previous | 618.806 | 924.49 | 96.46 | Reference |
| Equal contributions toward 20% | 613.890 | 897.41 | 94.50 | Selected |
| Lower donor toward 2% | 614.117 | 898.54 | 93.65 | Passed, ranked second |
| Lower donor toward 10% | 614.071 | 900.73 | 94.33 | January timing worsened |

We froze [the selected method](frozen.json), its implementation, evaluation and screening code at 008a50a412fd2426d41f16bc9c2edb0490fe2291 before retrieving the new windows. [Screening](evidence/screen.json) stopped after 16 planned starts. Three overlapped earlier records, one lacked forcing, ten exceeded the marine chloride threshold and two met the forcing and coverage checks. Spin means were 9,246 and 10,274 mg/L. Both had all 1,152 paired measurements per depth. Each ten-day input includes two days of spin. Only the control and the frozen choice were evaluated on these dates.

The new periods cut combined deep RMSE from 343.78 to 234.16 mg/L. All 76 original comparisons still beat their original reference. The earlier 237 tides were unchanged. Across all 370 tides, 342 predicted peaks remained below observations. The vertical RMSE margin was just 0.046 mg/L across 33,269 pairs. It meets the prespecified limit, but it is too small to claim a reliable improvement in vertical structure. The reduction in deep and peak errors supports the historical promotion. The new records are a narrow test of high freshwater influence, with only two independent windows. Tides in a window are correlated.

## Benicia

The 28 alternatives include disabled checks and the previous six-opening experiment. Seven ran on all 19 periods. The five-day subset is part of the existing flood window and never counts twice in the pooled statistics. We use the full trial with the lowest five-day deep RMSE for diagnosis. None passed. This choice has no effect on the preferred method.

| Trial | Pooled deep | Pooled upper | Final six hours | Earlier peak MAE |
| --- | ---: | ---: | ---: | ---: |
| Existing replay | 7,320 | 5,364 | 3,098 | 5,130 |
| All western openings restricted | 4,470 | 4,827 | 2,220 | 7,380 |
| No western restriction | 5,422 | 6,144 | 3,623 | 4,242 |
| Third opening only | 4,505 | 5,517 | 2,672 | 5,448 |
| Third below 5 m | 4,609 | 5,631 | 2,465 | 5,442 |
| Third below 5 m with flood mixing | 4,596 | 5,642 | 2,432 | 5,448 |
| Third below 11 m | 4,874 | 5,930 | 2,843 | 4,976 |
| Third below 11 m with flood mixing | 4,843 | 5,919 | 2,812 | 5,005 |

All errors are in µS/cm. The first three columns are RMSE. The final column compares the four daily maxima from 10 through 13 February. The featured trial retained all 60 original wins but missed the five-day, ebb, flood, late, final-day and pooled upper checks. The July 2023 and November 2024 periods remain in reserve.

## Hurricane Sandy

We retained the four parent and nine shoreline controls. The [island experiment](island17.py) uses the refined elevation grid and channel cores together across all grids and events. Three smaller tests on the coarser Sandy grid isolate the elevation grid and the two sides of the island. They cannot qualify in isolation. The [Bergen Point record](evidence/bergen.json) is an additional check of relative level and timing. It contributes no forcing or absolute height score.

The five Sandy shoreline trials all peaked 12 minutes early and 34.4 to 35.1 cm low. The full digital record remains unavailable at Keansburg. The December 2022 trial passed on the 63 m shoreline grid and peaked 18 minutes early on the 94 m grid. The two January 2024 peaks were 11.5 and 11.7 cm high. The existing storm configuration remains preferred.
