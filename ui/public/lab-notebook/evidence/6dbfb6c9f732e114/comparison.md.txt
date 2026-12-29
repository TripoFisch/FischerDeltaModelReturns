# Temperature and flow comparison tables

Values in °C are temperature RMSE unless marked otherwise. Smaller values are better for errors. All tabulated interval scores use the same 80% target, so the best range also needs good coverage.

## 2024

### Which days were caught?

Place | Forecast pairs on qualifying days | Correct forecasts | Distinct crossing days | Detected dates | Clean and clear | Such dates missed
---|---:|---:|---:|---:|---:|---:
FRA | 58 | 1 | 6 | 1 | 4 | 4
GRL | 28 | 0 | 2 | 0 | 1 | 1

### Paired gauges and wider watershed

Rule | Bend | Gridley | Paired overall | Paired hourly | Paired day 14 | Nine sites | Nine sites day 14
---|---:|---:|---:|---:|---:|---:|---:
hold | 1.059 | 1.047 | 1.053 | 1.328 | 1.185 | 0.861 | 0.954
daily | 0.703 | 1.074 | 0.908 | 1.209 | 1.023 | 0.774 | 0.883
branch | 0.688 | 0.823 | 0.759 | 0.801 | 0.819 | 0.662 | 0.733
sqrt | 0.713 | 0.839 | 0.779 | 0.822 | 0.851 | 0.667 | 0.741
inverse | 0.743 | 0.855 | 0.801 | 0.844 | 0.888 | 0.673 | 0.751
exchange | 0.717 | 0.844 | 0.783 | 0.826 | 0.858 | 0.668 | 0.743
range | 0.688 | 0.823 | 0.759 | 0.801 | 0.819 | 0.662 | 0.733
range3 | 0.688 | 0.823 | 0.759 | 0.801 | 0.819 | 0.662 | 0.733
both | 0.717 | 0.844 | 0.783 | 0.826 | 0.858 | 0.668 | 0.743

### Every thermometer

Station | Daily cases | Held | Previous | Square root | Day 14 previous | Day 14 square root | Six hours warm | Missed | False
---|---:|---:|---:|---:|---:|---:|---:|---:|---:
KWK25 | 546 | 0.229 | 0.252 | 0.252 | 0.335 | 0.335 | 0 | 0 | 0
CCR25 | 546 | 0.560 | 0.290 | 0.290 | 0.360 | 0.360 | 0 | 0 | 0
BSF25 | 546 | 0.637 | 0.475 | 0.475 | 0.593 | 0.593 | 0 | 0 | 0
BND25 | 546 | 1.059 | 0.688 | 0.713 | 0.822 | 0.868 | 0 | 0 | 0
RDB25 | 546 | 0.800 | 0.853 | 0.853 | 1.015 | 1.015 | 0 | 0 | 0
FTA25 | 546 | 1.078 | 0.813 | 0.813 | 0.802 | 0.802 | 476 | 4 | 0
FOW25 | 546 | 1.108 | 0.790 | 0.790 | 0.782 | 0.782 | 546 | 1 | 0
GRL25 | 546 | 1.047 | 0.823 | 0.839 | 0.815 | 0.834 | 514 | 0 | 0
FRA25 | 546 | 0.807 | 0.634 | 0.634 | 0.786 | 0.786 | 465 | 69 | 65

### Gridley at matching agency dates

Rule | Paired days | Flow RMSE m³/s | Temperature RMSE | Bias | Day 14
---|---:|---:|---:|---:|---:
held | 42 | 28.497 | 1.799 | -0.993 | 1.776
local | 42 | 25.131 | 1.420 | -0.641 | 1.173
official_q | 42 | 27.598 | 1.420 | -0.641 | 1.173
local_sqrt | 42 | 25.131 | 1.446 | -0.660 | 1.220
local_exchange | 42 | 25.131 | 1.452 | -0.664 | 1.231
local_inverse | 42 | 25.131 | 1.471 | -0.676 | 1.263
official_sqrt | 42 | 27.598 | 1.419 | -0.650 | 1.172
official_exchange | 42 | 27.598 | 1.419 | -0.651 | 1.171
official_inverse | 42 | 27.598 | 1.419 | -0.658 | 1.170
traces_sqrt | 42 | 27.598 | 1.419 | -0.650 | 1.172
traces_exchange | 42 | 27.598 | 1.419 | -0.651 | 1.171
traces_inverse | 42 | 27.598 | 1.419 | -0.658 | 1.170

### Temperature uncertainty

Scenario | Coverage % | Width | Score | CRPS | Day 14 coverage % | Day 14 width | Day 14 score | Day 14 CRPS
---|---:|---:|---:|---:|---:|---:|---:|---:
intact | 81.502 | 1.971 | 2.490 | 0.374 | 66.097 | 1.558 | 2.643 | 0.443
shuffle | 81.502 | 1.971 | 2.490 | 0.374 | 66.097 | 1.558 | 2.643 | 0.443
center | 84.595 | 1.971 | 2.596 | 0.357 | 69.231 | 1.558 | 2.963 | 0.418
reflect | 90.395 | 2.295 | 2.629 | 0.370 | 88.319 | 2.503 | 2.813 | 0.436
recent | 69.495 | 1.443 | 2.599 | 0.404 | 64.957 | 1.388 | 2.589 | 0.445
timing | 81.095 | 1.941 | 2.476 | 0.375 | 64.387 | 1.541 | 2.711 | 0.448
symmetric_time | 90.680 | 2.285 | 2.620 | 0.370 | 88.604 | 2.507 | 2.813 | 0.438

## 2026

### Which days were caught?

Place | Forecast pairs on qualifying days | Correct forecasts | Distinct crossing days | Detected dates | Clean and clear | Such dates missed
---|---:|---:|---:|---:|---:|---:
FRA | 63 | 3 | 5 | 2 | 1 | 1
GRL | 15 | 1 | 3 | 1 | 0 | 0

### Paired gauges and wider watershed

Rule | Bend | Gridley | Paired overall | Paired hourly | Paired day 14 | Nine sites | Nine sites day 14
---|---:|---:|---:|---:|---:|---:|---:
hold | 0.889 | 0.903 | 0.895 | 1.177 | 1.135 | 0.844 | 1.014
daily | 0.636 | 0.886 | 0.757 | 1.075 | 1.036 | 0.754 | 0.948
branch | 0.515 | 0.791 | 0.651 | 0.738 | 0.838 | 0.616 | 0.728
sqrt | 0.520 | 0.803 | 0.660 | 0.746 | 0.861 | 0.618 | 0.733
inverse | 0.527 | 0.815 | 0.669 | 0.754 | 0.886 | 0.619 | 0.739
exchange | 0.521 | 0.804 | 0.661 | 0.747 | 0.865 | 0.618 | 0.734
range | 0.515 | 0.791 | 0.651 | 0.739 | 0.838 | 0.616 | 0.728
range3 | 0.515 | 0.791 | 0.651 | 0.739 | 0.838 | 0.616 | 0.728
both | 0.521 | 0.804 | 0.661 | 0.748 | 0.865 | 0.618 | 0.734

### Every thermometer

Station | Daily cases | Held | Previous | Square root | Day 14 previous | Day 14 square root | Six hours warm | Missed | False
---|---:|---:|---:|---:|---:|---:|---:|---:|---:
KWK25 | 539 | 0.243 | 0.160 | 0.160 | 0.173 | 0.173 | 0 | 0 | 0
CCR25 | 539 | 0.601 | 0.219 | 0.219 | 0.270 | 0.270 | 0 | 0 | 0
BSF25 | 539 | 0.502 | 0.355 | 0.355 | 0.438 | 0.438 | 0 | 0 | 0
BND25 | 439 | 0.889 | 0.515 | 0.520 | 0.600 | 0.612 | 0 | 0 | 0
RDB25 | 539 | 0.780 | 0.637 | 0.637 | 0.739 | 0.739 | 0 | 0 | 0
FTA25 | 539 | 1.029 | 0.782 | 0.782 | 0.966 | 0.966 | 424 | 11 | 54
FOW25 | 539 | 1.066 | 0.773 | 0.773 | 0.950 | 0.950 | 475 | 3 | 41
GRL25 | 346 | 0.903 | 0.791 | 0.803 | 1.059 | 1.091 | 303 | 0 | 5
FRA25 | 531 | 1.177 | 0.885 | 0.885 | 0.878 | 0.878 | 303 | 117 | 107

### Gridley at matching agency dates

Rule | Paired days | Flow RMSE m³/s | Temperature RMSE | Bias | Day 14
---|---:|---:|---:|---:|---:
held | 21 | 29.858 | 0.488 | -0.116 | 0.725
local | 21 | 45.247 | 0.677 | 0.576 | 1.281
official_q | 21 | 13.451 | 0.677 | 0.576 | 1.281
local_sqrt | 21 | 45.247 | 0.656 | 0.553 | 1.306
local_exchange | 21 | 45.247 | 0.652 | 0.547 | 1.309
local_inverse | 21 | 45.247 | 0.642 | 0.532 | 1.331
official_sqrt | 21 | 13.451 | 0.603 | 0.493 | 1.218
official_exchange | 21 | 13.451 | 0.588 | 0.474 | 1.205
official_inverse | 21 | 13.451 | 0.541 | 0.418 | 1.162
traces_sqrt | 21 | 13.451 | 0.603 | 0.493 | 1.218
traces_exchange | 21 | 13.451 | 0.588 | 0.474 | 1.205
traces_inverse | 21 | 13.451 | 0.541 | 0.418 | 1.162

### Temperature uncertainty

Scenario | Coverage % | Width | Score | CRPS | Day 14 coverage % | Day 14 width | Day 14 score | Day 14 CRPS
---|---:|---:|---:|---:|---:|---:|---:|---:
intact | 76.725 | 1.915 | 2.794 | 0.425 | 52.923 | 1.538 | 4.141 | 0.621
shuffle | 76.725 | 1.915 | 2.794 | 0.425 | 52.923 | 1.538 | 4.141 | 0.621
center | 87.319 | 1.915 | 2.340 | 0.332 | 72.000 | 1.538 | 2.403 | 0.395
reflect | 92.110 | 2.255 | 2.519 | 0.345 | 95.385 | 2.479 | 2.592 | 0.412
recent | 68.264 | 1.666 | 3.061 | 0.463 | 57.538 | 1.418 | 4.122 | 0.637
timing | 76.989 | 1.897 | 2.776 | 0.425 | 52.615 | 1.529 | 4.188 | 0.624
symmetric_time | 92.484 | 2.246 | 2.492 | 0.345 | 95.692 | 2.472 | 2.584 | 0.413
