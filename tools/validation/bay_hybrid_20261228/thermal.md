# How far off was the water temperature?

Sturgeon used the last clean temperature, its weekly cycle and predicted sunlight as the reference. The new calculation also asks how fast unusual warmth or cooling has faded in past seasons. It gives less weight to the historical curve where years differed more. Freeport and BDL fall back to the earlier calculation because they lack enough complete years.

A forecast here is a reconstruction based on **measurement time**. We cannot tell when those readings reached a forecast service. This is not a comparison with DSM2. A common temperature forecast from that system was unavailable. The hold assumes the last reading stays unchanged.

The site and lead tables use the error of a day's mean temperature in °C. Lower error is better. A positive bias means too warm. The 90th percentile shows how large the absolute miss was at the upper end of these historical examples. It does not give a guaranteed limit. Consecutive forecasts share weather and verification days.

The method was developed on 2024 and 2026 and [frozen](climate-lock.json) before testing 2023. All seasonal calibration data predate 2023. July 1 through November 19 gives 142 possible starts each year at 08 UTC. There must be at least 18 paired hours in a day. The **spaced** column uses one start every fourteen days, beginning July 1. The [numerical tables](memory-verification.json) include the complete error distributions and comparisons.

## 2023 · Independent test

Station | Station-days | Hold RMSE | Reference RMSE | New RMSE | New bias | 90th percentile | Change in RMSE
---|---:|---:|---:|---:|---:|---:|---:
FPT | 1,697 | 1.081 | 0.908 | 0.908 | +0.135 | 1.518 | Reference kept
LIS | 1,963 | 1.766 | 1.445 | 1.207 | -0.152 | 2.045 | -16.44%
VER | 1,935 | 1.700 | 1.650 | 1.544 | +0.256 | 2.743 | -6.41%
MRZ | 1,988 | 0.951 | 0.660 | 0.588 | -0.008 | 0.986 | -10.87%
MOK | 1,822 | 1.131 | 0.887 | 0.850 | +0.028 | 1.417 | -4.13%
RRI | 1,988 | 1.233 | 1.008 | 0.957 | +0.163 | 1.573 | -5.02%
MAL | 1,988 | 0.955 | 0.727 | 0.656 | -0.063 | 1.101 | -9.87%
RVB | 1,988 | 1.151 | 0.920 | 0.865 | -0.015 | 1.480 | -5.92%
BDL | 1,774 | 1.364 | 1.242 | 1.242 | +0.047 | 2.185 | Reference kept
HOL | 1,932 | 1.401 | 1.116 | 0.921 | +0.003 | 1.524 | -17.46%
OH4 | 1,467 | 1.323 | 1.016 | 0.900 | +0.108 | 1.535 | -11.39%
TRN | 1,946 | 1.168 | 0.798 | 0.736 | +0.001 | 1.279 | -7.76%

### Rivers · 2023

Day | Paired days | Hold | Reference | New | Bias | Median miss | 90th percentile | Spaced RMSE
---|---:|---:|---:|---:|---:|---:|---:|---:
1 | 821 | 0.495 | 0.467 | 0.468 | +0.043 | 0.173 | 0.480 | 0.525
2 | 819 | 0.674 | 0.673 | 0.664 | +0.041 | 0.320 | 0.912 | 1.057
3 | 817 | 0.828 | 0.831 | 0.808 | +0.047 | 0.419 | 1.266 | 0.881
4 | 814 | 0.972 | 0.968 | 0.930 | +0.044 | 0.504 | 1.457 | 0.914
5 | 814 | 1.096 | 1.074 | 1.019 | +0.049 | 0.566 | 1.546 | 0.904
6 | 814 | 1.203 | 1.152 | 1.082 | +0.056 | 0.643 | 1.615 | 0.917
7 | 814 | 1.306 | 1.219 | 1.135 | +0.064 | 0.736 | 1.732 | 0.954
8 | 813 | 1.398 | 1.267 | 1.168 | +0.071 | 0.757 | 1.825 | 1.065
9 | 812 | 1.487 | 1.304 | 1.189 | +0.079 | 0.801 | 1.864 | 1.228
10 | 811 | 1.570 | 1.327 | 1.200 | +0.083 | 0.815 | 1.892 | 1.181
11 | 811 | 1.644 | 1.333 | 1.195 | +0.087 | 0.836 | 1.915 | 1.092
12 | 811 | 1.717 | 1.338 | 1.191 | +0.094 | 0.841 | 1.869 | 1.086
13 | 811 | 1.793 | 1.348 | 1.197 | +0.102 | 0.826 | 1.856 | 1.104
14 | 811 | 1.868 | 1.360 | 1.208 | +0.104 | 0.817 | 1.923 | 1.147
full | 11,393 | 1.353 | 1.151 | 1.056 | +0.069 | 0.608 | 1.696 | 1.018

### Interior Delta · 2023

Day | Paired days | Hold | Reference | New | Bias | Median miss | 90th percentile | Spaced RMSE
---|---:|---:|---:|---:|---:|---:|---:|---:
1 | 798 | 0.228 | 0.221 | 0.217 | +0.033 | 0.120 | 0.354 | 0.260
2 | 795 | 0.442 | 0.431 | 0.420 | +0.029 | 0.258 | 0.684 | 0.519
3 | 794 | 0.633 | 0.607 | 0.587 | +0.029 | 0.367 | 0.969 | 0.601
4 | 792 | 0.794 | 0.745 | 0.714 | +0.029 | 0.432 | 1.139 | 0.607
5 | 792 | 0.932 | 0.854 | 0.812 | +0.021 | 0.508 | 1.302 | 0.630
6 | 791 | 1.054 | 0.943 | 0.890 | +0.015 | 0.536 | 1.452 | 0.752
7 | 791 | 1.163 | 1.014 | 0.950 | +0.009 | 0.569 | 1.587 | 0.862
8 | 789 | 1.261 | 1.072 | 0.996 | +0.004 | 0.626 | 1.647 | 0.972
9 | 791 | 1.353 | 1.118 | 1.031 | -0.001 | 0.647 | 1.677 | 1.114
10 | 791 | 1.441 | 1.152 | 1.052 | -0.005 | 0.691 | 1.736 | 1.111
11 | 792 | 1.528 | 1.180 | 1.069 | -0.011 | 0.743 | 1.744 | 1.074
12 | 793 | 1.614 | 1.204 | 1.082 | -0.013 | 0.776 | 1.746 | 1.075
13 | 793 | 1.704 | 1.227 | 1.095 | -0.011 | 0.835 | 1.717 | 1.090
14 | 793 | 1.793 | 1.243 | 1.101 | -0.007 | 0.835 | 1.701 | 1.067
full | 11,095 | 1.229 | 0.979 | 0.899 | +0.009 | 0.521 | 1.502 | 0.881

### Temperature-range checks · 2023

Misses are observations inside the configured interval called outside. False alarms are observations outside called inside. Each state gets half of the weight in balanced error. These checks use temperature only, with no evidence about fish presence or catches.

Group | Lead | Range | Inside / outside | Misses before → after | False alarms before → after | Balanced error before → after
---|---|---|---:|---:|---:|---:
rivers | all | white | 9,851 / 1,542 | 533 → 466 | 252 → 197 | 10.877% → 8.753%
rivers | all | green | 7,377 / 4,016 | 651 → 574 | 554 → 564 | 11.310% → 10.912%
rivers | first | white | 4,905 / 808 | 235 → 215 | 127 → 116 | 10.254% → 9.370%
rivers | first | green | 3,678 / 2,035 | 236 → 223 | 199 → 204 | 8.098% → 8.044%
rivers | second | white | 4,946 / 734 | 298 → 251 | 125 → 81 | 11.528% → 8.055%
rivers | second | green | 3,699 / 1,981 | 415 → 351 | 355 → 360 | 14.570% → 13.831%
rivers | 14 | white | 709 / 102 | 44 → 35 | 15 → 10 | 10.456% → 7.370%
rivers | 14 | green | 527 / 284 | 62 → 56 | 52 → 52 | 15.037% → 14.468%
interior | all | white | 8,980 / 2,115 | 422 → 370 | 162 → 151 | 6.179% → 5.630%
interior | all | green | 6,066 / 5,029 | 574 → 516 | 402 → 380 | 8.728% → 8.031%
interior | first | white | 4,459 / 1,094 | 173 → 156 | 60 → 58 | 4.682% → 4.400%
interior | first | green | 2,987 / 2,566 | 220 → 203 | 151 → 141 | 6.625% → 6.146%
interior | second | white | 4,521 / 1,021 | 249 → 214 | 102 → 93 | 7.749% → 6.921%
interior | second | green | 3,079 / 2,463 | 354 → 313 | 251 → 239 | 10.844% → 9.935%
interior | 14 | white | 653 / 140 | 37 → 30 | 14 → 12 | 7.833% → 6.583%
interior | 14 | green | 444 / 349 | 58 → 50 | 44 → 43 | 12.835% → 11.791%

[Checks excluding days within 0.5°C of an edge](climate-verified-2023.json) · [All horizons](memory-2023-scores.json)

## 2024 · Development

Station | Station-days | Hold RMSE | Reference RMSE | New RMSE | New bias | 90th percentile | Change in RMSE
---|---:|---:|---:|---:|---:|---:|---:
FPT | 1,703 | 1.069 | 0.793 | 0.793 | +0.232 | 1.420 | Reference kept
LIS | 1,988 | 1.798 | 1.506 | 1.211 | +0.049 | 1.994 | -19.63%
VER | 1,942 | 1.962 | 1.749 | 1.539 | +0.034 | 2.413 | -12.01%
MRZ | 1,988 | 0.957 | 0.784 | 0.657 | +0.144 | 1.059 | -16.19%
MOK | 1,758 | 1.147 | 0.918 | 0.854 | +0.147 | 1.427 | -6.96%
RRI | 1,988 | 1.433 | 1.230 | 1.097 | +0.266 | 1.773 | -10.80%
MAL | 1,988 | 1.031 | 0.903 | 0.752 | +0.131 | 1.110 | -16.73%
RVB | 1,988 | 1.133 | 0.923 | 0.846 | +0.189 | 1.387 | -8.42%
BDL | 1,988 | 1.317 | 1.211 | 1.211 | +0.187 | 2.001 | Reference kept
HOL | 1,745 | 1.471 | 1.273 | 1.072 | +0.113 | 1.744 | -15.76%
OH4 | 1,655 | 1.408 | 1.197 | 1.049 | +0.203 | 1.800 | -12.38%
TRN | 1,740 | 1.330 | 1.192 | 1.065 | +0.199 | 1.770 | -10.63%

### Rivers · 2024

Day | Paired days | Hold | Reference | New | Bias | Median miss | 90th percentile | Spaced RMSE
---|---:|---:|---:|---:|---:|---:|---:|---:
1 | 815 | 0.474 | 0.374 | 0.370 | +0.069 | 0.164 | 0.457 | 0.311
2 | 811 | 0.677 | 0.619 | 0.600 | +0.078 | 0.294 | 0.815 | 0.586
3 | 810 | 0.894 | 0.827 | 0.790 | +0.083 | 0.409 | 1.152 | 0.865
4 | 810 | 1.064 | 0.981 | 0.924 | +0.096 | 0.479 | 1.448 | 0.924
5 | 810 | 1.194 | 1.095 | 1.015 | +0.110 | 0.564 | 1.591 | 0.935
6 | 811 | 1.295 | 1.170 | 1.068 | +0.121 | 0.609 | 1.688 | 1.065
7 | 812 | 1.379 | 1.222 | 1.098 | +0.137 | 0.688 | 1.763 | 1.139
8 | 811 | 1.464 | 1.274 | 1.126 | +0.155 | 0.743 | 1.822 | 1.066
9 | 810 | 1.569 | 1.347 | 1.177 | +0.166 | 0.788 | 1.884 | 1.055
10 | 812 | 1.679 | 1.421 | 1.228 | +0.171 | 0.813 | 1.898 | 1.155
11 | 813 | 1.775 | 1.475 | 1.259 | +0.177 | 0.820 | 1.940 | 1.327
12 | 815 | 1.862 | 1.517 | 1.276 | +0.195 | 0.804 | 1.932 | 1.466
13 | 814 | 1.949 | 1.562 | 1.295 | +0.217 | 0.806 | 2.046 | 1.543
14 | 813 | 2.043 | 1.615 | 1.322 | +0.234 | 0.844 | 2.125 | 1.538
full | 11,367 | 1.455 | 1.231 | 1.074 | +0.144 | 0.578 | 1.727 | 1.121

### Interior Delta · 2024

Day | Paired days | Hold | Reference | New | Bias | Median miss | 90th percentile | Spaced RMSE
---|---:|---:|---:|---:|---:|---:|---:|---:
1 | 796 | 0.216 | 0.212 | 0.211 | +0.043 | 0.132 | 0.351 | 0.226
2 | 794 | 0.444 | 0.438 | 0.430 | +0.056 | 0.258 | 0.741 | 0.543
3 | 794 | 0.654 | 0.635 | 0.616 | +0.075 | 0.370 | 0.990 | 0.802
4 | 793 | 0.828 | 0.792 | 0.759 | +0.098 | 0.501 | 1.180 | 0.799
5 | 795 | 0.975 | 0.919 | 0.870 | +0.120 | 0.591 | 1.342 | 0.770
6 | 794 | 1.097 | 1.020 | 0.953 | +0.147 | 0.674 | 1.489 | 0.814
7 | 793 | 1.209 | 1.107 | 1.020 | +0.171 | 0.765 | 1.656 | 0.858
8 | 794 | 1.306 | 1.178 | 1.072 | +0.192 | 0.775 | 1.781 | 0.894
9 | 791 | 1.402 | 1.246 | 1.122 | +0.206 | 0.785 | 1.847 | 0.916
10 | 792 | 1.501 | 1.312 | 1.171 | +0.220 | 0.809 | 1.980 | 1.023
11 | 793 | 1.595 | 1.371 | 1.216 | +0.231 | 0.840 | 2.048 | 1.117
12 | 794 | 1.691 | 1.427 | 1.256 | +0.250 | 0.864 | 2.039 | 1.260
13 | 791 | 1.777 | 1.480 | 1.296 | +0.271 | 0.876 | 2.107 | 1.359
14 | 790 | 1.891 | 1.551 | 1.345 | +0.301 | 0.922 | 2.176 | 1.430
full | 11,104 | 1.282 | 1.119 | 1.007 | +0.170 | 0.601 | 1.680 | 0.965

### Temperature-range checks · 2024

Misses are observations inside the configured interval called outside. False alarms are observations outside called inside. Each state gets half of the weight in balanced error. These checks use temperature only, with no evidence about fish presence or catches.

Group | Lead | Range | Inside / outside | Misses before → after | False alarms before → after | Balanced error before → after
---|---|---|---:|---:|---:|---:
rivers | all | white | 8,833 / 2,534 | 430 → 378 | 379 → 402 | 9.912% → 10.072%
rivers | all | green | 6,484 / 4,883 | 727 → 581 | 572 → 621 | 11.463% → 10.839%
rivers | first | white | 4,331 / 1,348 | 169 → 143 | 169 → 180 | 8.220% → 8.327%
rivers | first | green | 3,179 / 2,500 | 273 → 205 | 257 → 274 | 9.434% → 8.704%
rivers | second | white | 4,502 / 1,186 | 261 → 235 | 210 → 222 | 11.752% → 11.969%
rivers | second | green | 3,305 / 2,383 | 454 → 376 | 315 → 347 | 13.478% → 12.969%
rivers | 14 | white | 652 / 161 | 38 → 34 | 28 → 29 | 11.610% → 11.614%
rivers | 14 | green | 476 / 337 | 70 → 58 | 45 → 54 | 14.029% → 14.104%
interior | all | white | 9,414 / 1,690 | 612 → 562 | 145 → 139 | 7.540% → 7.097%
interior | all | green | 5,849 / 5,255 | 716 → 659 | 972 → 978 | 15.369% → 14.939%
interior | first | white | 4,599 / 960 | 214 → 195 | 78 → 75 | 6.389% → 6.026%
interior | first | green | 2,856 / 2,703 | 274 → 261 | 324 → 337 | 10.790% → 10.803%
interior | second | white | 4,815 / 730 | 398 → 367 | 67 → 64 | 8.722% → 8.195%
interior | second | green | 2,993 / 2,552 | 442 → 398 | 648 → 641 | 20.080% → 19.208%
interior | 14 | white | 698 / 92 | 63 → 58 | 7 → 7 | 8.317% → 7.959%
interior | 14 | green | 426 / 364 | 66 → 62 | 104 → 97 | 22.032% → 20.601%

[Checks excluding days within 0.5°C of an edge](climate-verified-2024.json) · [All horizons](memory-2024-scores.json)

## 2026 · Development

Station | Station-days | Hold RMSE | Reference RMSE | New RMSE | New bias | 90th percentile | Change in RMSE
---|---:|---:|---:|---:|---:|---:|---:
FPT | 1,296 | 2.085 | 1.278 | 1.278 | +0.191 | 1.906 | Reference kept
LIS | 1,961 | 1.589 | 1.338 | 1.054 | +0.041 | 1.808 | -21.22%
VER | 1,545 | 1.562 | 1.342 | 1.146 | +0.056 | 1.893 | -14.56%
MRZ | 1,960 | 0.859 | 0.703 | 0.589 | +0.008 | 0.986 | -16.16%
MOK | 1,961 | 1.065 | 0.860 | 0.771 | +0.061 | 1.398 | -10.35%
RRI | 1,988 | 1.242 | 1.020 | 0.831 | +0.152 | 1.151 | -18.58%
MAL | 1,988 | 0.878 | 0.720 | 0.609 | -0.001 | 1.020 | -15.48%
RVB | 1,988 | 1.020 | 0.814 | 0.705 | +0.060 | 1.220 | -13.32%
BDL | 1,837 | 1.166 | 1.050 | 1.050 | +0.043 | 1.788 | Reference kept
HOL | 1,961 | 1.329 | 1.118 | 0.902 | +0.028 | 1.517 | -19.32%
OH4 | 1,267 | 0.954 | 0.860 | 0.748 | +0.240 | 1.301 | -12.94%
TRN | 1,961 | 1.077 | 0.822 | 0.664 | +0.113 | 1.177 | -19.22%

### Rivers · 2026

Day | Paired days | Hold | Reference | New | Bias | Median miss | 90th percentile | Spaced RMSE
---|---:|---:|---:|---:|---:|---:|---:|---:
1 | 778 | 0.606 | 0.392 | 0.389 | +0.090 | 0.154 | 0.414 | 0.434
2 | 775 | 0.800 | 0.539 | 0.523 | +0.085 | 0.248 | 0.743 | 0.480
3 | 774 | 0.909 | 0.679 | 0.646 | +0.082 | 0.325 | 1.007 | 0.670
4 | 772 | 1.018 | 0.801 | 0.748 | +0.080 | 0.378 | 1.105 | 0.815
5 | 770 | 1.126 | 0.905 | 0.833 | +0.082 | 0.424 | 1.289 | 0.868
6 | 768 | 1.231 | 0.997 | 0.903 | +0.084 | 0.473 | 1.405 | 0.945
7 | 767 | 1.336 | 1.085 | 0.967 | +0.083 | 0.534 | 1.569 | 1.032
8 | 764 | 1.440 | 1.165 | 1.022 | +0.077 | 0.550 | 1.695 | 1.010
9 | 762 | 1.540 | 1.240 | 1.072 | +0.078 | 0.597 | 1.837 | 0.982
10 | 760 | 1.625 | 1.295 | 1.103 | +0.080 | 0.608 | 1.834 | 1.004
11 | 758 | 1.703 | 1.341 | 1.123 | +0.080 | 0.617 | 1.872 | 1.004
12 | 757 | 1.781 | 1.383 | 1.142 | +0.077 | 0.653 | 1.914 | 0.994
13 | 754 | 1.853 | 1.421 | 1.159 | +0.072 | 0.652 | 1.913 | 1.052
14 | 752 | 1.921 | 1.451 | 1.168 | +0.067 | 0.668 | 1.925 | 1.515
full | 10,711 | 1.403 | 1.097 | 0.944 | +0.080 | 0.451 | 1.523 | 0.950

### Interior Delta · 2026

Day | Paired days | Hold | Reference | New | Bias | Median miss | 90th percentile | Spaced RMSE
---|---:|---:|---:|---:|---:|---:|---:|---:
1 | 796 | 0.192 | 0.187 | 0.184 | +0.042 | 0.110 | 0.298 | 0.217
2 | 792 | 0.378 | 0.367 | 0.355 | +0.047 | 0.220 | 0.590 | 0.436
3 | 790 | 0.548 | 0.525 | 0.501 | +0.053 | 0.312 | 0.827 | 0.496
4 | 789 | 0.699 | 0.659 | 0.621 | +0.061 | 0.397 | 1.037 | 0.606
5 | 788 | 0.830 | 0.770 | 0.716 | +0.069 | 0.467 | 1.194 | 0.680
6 | 787 | 0.944 | 0.860 | 0.790 | +0.077 | 0.509 | 1.345 | 0.807
7 | 786 | 1.047 | 0.935 | 0.847 | +0.082 | 0.556 | 1.421 | 0.915
8 | 785 | 1.137 | 0.996 | 0.890 | +0.083 | 0.582 | 1.442 | 0.920
9 | 784 | 1.220 | 1.046 | 0.921 | +0.082 | 0.587 | 1.518 | 0.914
10 | 783 | 1.294 | 1.086 | 0.942 | +0.081 | 0.601 | 1.564 | 0.884
11 | 782 | 1.362 | 1.116 | 0.954 | +0.081 | 0.588 | 1.564 | 0.875
12 | 781 | 1.425 | 1.138 | 0.958 | +0.079 | 0.584 | 1.625 | 0.882
13 | 780 | 1.487 | 1.156 | 0.957 | +0.078 | 0.561 | 1.634 | 0.910
14 | 779 | 1.548 | 1.171 | 0.953 | +0.074 | 0.584 | 1.615 | 0.939
full | 11,002 | 1.087 | 0.909 | 0.793 | +0.071 | 0.431 | 1.349 | 0.780

### Temperature-range checks · 2026

Misses are observations inside the configured interval called outside. False alarms are observations outside called inside. Each state gets half of the weight in balanced error. These checks use temperature only, with no evidence about fish presence or catches.

Group | Lead | Range | Inside / outside | Misses before → after | False alarms before → after | Balanced error before → after
---|---|---|---:|---:|---:|---:
rivers | all | white | 8,490 / 2,221 | 207 → 200 | 207 → 125 | 5.879% → 3.992%
rivers | all | green | 6,727 / 3,984 | 473 → 411 | 528 → 490 | 10.142% → 9.204%
rivers | first | white | 4,246 / 1,158 | 80 → 78 | 70 → 47 | 3.965% → 2.948%
rivers | first | green | 3,379 / 2,025 | 206 → 183 | 169 → 166 | 7.221% → 6.807%
rivers | second | white | 4,244 / 1,063 | 127 → 122 | 137 → 78 | 7.940% → 5.106%
rivers | second | green | 3,348 / 1,959 | 267 → 228 | 359 → 324 | 13.150% → 11.675%
rivers | 14 | white | 607 / 145 | 23 → 18 | 22 → 11 | 9.481% → 5.276%
rivers | 14 | green | 483 / 269 | 38 → 34 | 51 → 50 | 13.413% → 12.813%
interior | all | white | 9,322 / 1,680 | 249 → 326 | 283 → 119 | 9.758% → 5.290%
interior | all | green | 6,592 / 4,410 | 491 → 516 | 908 → 756 | 14.019% → 12.485%
interior | first | white | 4,639 / 889 | 125 → 149 | 116 → 79 | 7.871% → 6.049%
interior | first | green | 3,266 / 2,262 | 238 → 242 | 292 → 276 | 10.098% → 9.806%
interior | second | white | 4,683 / 791 | 124 → 177 | 167 → 40 | 11.880% → 4.418%
interior | second | green | 3,326 / 2,148 | 253 → 274 | 616 → 480 | 18.142% → 15.292%
interior | 14 | white | 674 / 105 | 16 → 27 | 23 → 1 | 12.139% → 2.479%
interior | 14 | green | 481 / 298 | 29 → 36 | 91 → 66 | 18.283% → 14.816%

[Checks excluding days within 0.5°C of an edge](climate-verified-2026.json) · [All horizons](memory-2026-scores.json)
