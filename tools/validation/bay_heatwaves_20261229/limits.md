# Temperature on the fourteenth day

Each listed July to November group had at least 20 earlier local errors and 60 in its area before it received a range. These comparisons use the daily mean from all predicted hours compared to the mean of at least 18 observed hours. Errors, width and score are in °C. The nominal range is 80%. Width is the full distance from the lower limit to the upper limit.

Year and area | Matched station-days | Hold RMSE | Extended RMSE | Three-cycle RMSE | Hold coverage | Extended coverage | Three-cycle coverage | Three-cycle width | Three-cycle score
---|---:|---:|---:|---:|---:|---:|---:|---:|---:
2023-interior | 591 | 1.864 | 1.003 | 0.960 | 68.87% | 81.05% | 81.05% | 2.508 | 3.370
2023-rivers | 608 | 1.922 | 1.100 | 1.093 | 71.05% | 87.01% | 85.36% | 3.236 | 3.920
2024-interior | 590 | 2.086 | 1.296 | 1.150 | 57.29% | 75.25% | 75.93% | 2.600 | 4.333
2024-rivers | 610 | 2.227 | 1.316 | 1.164 | 63.93% | 71.15% | 74.43% | 2.673 | 4.507
2026-interior | 570 | 1.701 | 0.943 | 0.880 | 59.30% | 77.19% | 81.93% | 2.233 | 3.164
2026-rivers | 513 | 1.935 | 1.121 | 1.110 | 67.45% | 77.58% | 78.95% | 2.546 | 4.128
Total | 3482 | 1.966 | 1.140 | 1.065 | 64.65% | 78.23% | 79.61% | 2.640 | 3.906

These years came after fitting. They have already informed the choice of candidates. Spring provided no supported day-14 interval. For the common day-14 comparison, only 2 of the 6 three-cycle panels met both the calibration and improvement criteria. Short spells matter even when an entire season is well covered.

Method | Day 14 coverage | Width | Interval score | Coverage checks passed (all / week 2 / day 14) | Worst eligible block | Blocks below 70%
---|---:|---:|---:|---:|---:|---:
hold | 64.65% | 3.680 | 7.143 | 0 / 0 / 0 | 27.78% | 17/59
seasonal | 77.23% | 2.918 | 4.437 | 0 / 0 / 0 | 44.01% | 17/59
short | 77.54% | 2.858 | 4.304 | 0 / 0 / 0 | 45.25% | 15/59
smooth | 78.23% | 2.793 | 4.211 | 0 / 0 / 0 | 45.54% | 13/59
middle | 79.61% | 2.640 | 3.906 | 6 / 6 / 2 | 45.16% | 12/59
autocorrelation | 79.87% | 2.689 | 3.939 | 6 / 6 / 2 | 49.09% | 12/59
contrastmean | 78.46% | 2.718 | 4.217 | 6 / 6 / 1 | 53.68% | 12/59
transition | 79.70% | 2.695 | 3.940 | 6 / 6 / 2 | 46.98% | 12/59
discord | 78.49% | 2.577 | 3.879 | 6 / 6 / 2 | 37.87% | 10/59
recent | 74.38% | 2.410 | 3.985 | 5 / 4 / 2 | 49.95% | 14/59
recent3 | 75.07% | 2.490 | 4.029 | 6 / 4 / 2 | 49.24% | 13/59

Each set of comparison checks has six panels. The score penalizes a miss by adding ten times the distance outside to the width. Date blocks cover all leads for 14 consecutive starts from July 1, including the final shorter block if at least 100 station-days had bounds. [Full results](bounds-full.json) include the number below and above each range, probability errors and individual gauge coverage. The supporting forecasts use [the same temperature controls](controls-scores.json).

## Daily and weekly excursions

An excursion is a daily mean outside the project indicator window. A weekly count uses seven complete days. The green window is 11.9 to 21.9°C and the white window is 9 to 24°C, both inclusive. No fish observations are being tested. These indicators cannot establish where fish were present or what anglers caught.

Calendar | Indicator | Method | Missed days | False alarms | Days off per week | Probability score | Daily pass | Weekly pass
---|---|---|---:|---:|---:|---:|---:|---:
spring | green | hold | 1422 | 390 | 1.2787 | 0.2634 | — | —
spring | green | seasonal | 961 | 590 | 1.0348 | 0.1878 | — | —
spring | green | short | 895 | 600 | 0.9949 | 0.1844 | — | —
spring | green | smooth | 884 | 595 | 0.9779 | 0.1759 | — | —
spring | green | middle | 799 | 589 | 0.9295 | 0.1691 | 8/12 | 7/12
spring | green | autocorrelation | 792 | 598 | 0.9269 | 0.1699 | 8/12 | 8/12
spring | green | contrastmean | 820 | 600 | 0.9456 | 0.1716 | 6/12 | 8/12
spring | green | transition | 801 | 603 | 0.9329 | 0.1699 | 6/12 | 8/12
spring | white | hold | 770 | 220 | 0.4724 | 0.1138 | — | —
spring | white | seasonal | 557 | 344 | 0.4112 | 0.0909 | — | —
spring | white | short | 528 | 335 | 0.3891 | 0.0901 | — | —
spring | white | smooth | 490 | 339 | 0.3628 | 0.0841 | — | —
spring | white | middle | 456 | 310 | 0.3475 | 0.0739 | 9/12 | 7/12
spring | white | autocorrelation | 443 | 341 | 0.3373 | 0.0680 | 8/12 | 8/12
spring | white | contrastmean | 437 | 362 | 0.3424 | 0.0697 | 6/12 | 7/12
spring | white | transition | 443 | 343 | 0.3390 | 0.0697 | 8/12 | 7/12
summer | green | hold | 3785 | 4558 | 0.8732 | 0.1348 | — | —
summer | green | seasonal | 3786 | 3256 | 0.7254 | 0.1136 | — | —
summer | green | short | 3507 | 3089 | 0.6806 | 0.1072 | — | —
summer | green | smooth | 3393 | 3029 | 0.6660 | 0.1045 | — | —
summer | green | middle | 2952 | 3013 | 0.6113 | 0.0952 | 9/12 | 11/12
summer | green | autocorrelation | 2955 | 3004 | 0.6087 | 0.0931 | 7/12 | 11/12
summer | green | contrastmean | 3260 | 2802 | 0.6221 | 0.0983 | 8/12 | 11/12
summer | green | transition | 2952 | 2990 | 0.6067 | 0.0936 | 9/12 | 10/12
summer | white | hold | 1488 | 2550 | 0.4266 | 0.0607 | — | —
summer | white | seasonal | 1133 | 2301 | 0.3581 | 0.0521 | — | —
summer | white | short | 1052 | 2201 | 0.3398 | 0.0492 | — | —
summer | white | smooth | 1052 | 2139 | 0.3319 | 0.0483 | — | —
summer | white | middle | 973 | 2080 | 0.3185 | 0.0477 | 3/12 | 4/12
summer | white | autocorrelation | 957 | 2063 | 0.3119 | 0.0464 | 6/12 | 7/12
summer | white | contrastmean | 1089 | 1900 | 0.3069 | 0.0462 | 5/12 | 9/12
summer | white | transition | 966 | 2081 | 0.3150 | 0.0469 | 4/12 | 6/12

The weekly probability score is the mean squared error for whether there was any excursion, using the deterministic forecast as 0 or 1. Lower is better. The three controls each candidate must improve on are seasonal, five-day and extended. Neither global gains nor daily cases with no events establish reliable detection. [Per-panel results](dose-full.json) include near-threshold sensitivity and the two directions of error separately.
