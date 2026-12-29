# The full upstream comparison

Smaller daily root mean squared error (RMSE) is better. Each day is weighted equally at each gauge. July–November and the shorter spring period are combined. The 2023 comparisons guided selection. The 2024 and 2026 measurements were retrieved after [the choices were locked](source-lock.json). Only the two named primary methods count as independent forecast tests.

The checks column counts river and season panels meeting every point requirement against the three controls on nominal inputs. Each year has four panels. A gain in the average alone does not qualify a change. The station and clock checks are on the [next page](reaches.md).

## Temperature in °C

Model | 2023 | Checks | 2024 | Checks | 2026 | Checks | Day 14 in 2024 | Day 14 in 2026
---|---:|---:|---:|---:|---:|---:|---:|---:
hold (control) | 1.013 | — | 0.771 | — | 0.851 | — | 0.925 | 1.020
mean (control) | 0.971 | — | 0.716 | — | 0.806 | — | 0.891 | 0.978
seasonal (control) | 1.437 | — | 1.115 | — | 0.914 | — | 1.460 | 1.147
direct (trial) | 1.531 | 0/4 | 1.289 | 1/4 | 1.026 | 0/4 | 1.666 | 1.359
smooth (trial) | 1.529 | 0/4 | 1.293 | 1/4 | 1.027 | 0/4 | 1.664 | 1.357
fading (trial) | 1.445 | 0/4 | 1.129 | 1/4 | 0.914 | 0/4 | 1.469 | 1.154
current (trial) | 1.230 | 0/4 | 1.131 | 1/4 | 1.075 | 0/4 | 1.398 | 1.323
previous (trial) | 1.368 | 0/4 | 1.211 | 1/4 | 1.063 | 0/4 | 1.543 | 1.361
split (trial) | 1.279 | 0/4 | 1.162 | 1/4 | 1.077 | 0/4 | 1.445 | 1.337
constant (trial) | 1.346 | 0/4 | 1.033 | 0/4 | 1.059 | 0/4 | 1.298 | 1.311
root (trial) | 1.272 | 0/4 | 0.827 | 0/4 | 0.848 | 0/4 | 1.034 | 1.035
inverse (trial) | 1.285 | 0/4 | 0.793 | 0/4 | 0.822 | 0/4 | 0.993 | 1.012
change (trial) | 0.951 | 1/4 | 0.687 | 1/4 | 0.758 | 0/4 | 0.860 | 0.924
propagate (trial) | 0.951 | 1/4 | 0.688 | 2/4 | 0.757 | 0/4 | 0.863 | 0.923
stationary (trial) | 0.960 | 1/4 | 0.701 | 2/4 | 0.785 | 0/4 | 0.870 | 0.962
plain (trial) | 0.963 | 1/4 | 0.704 | 1/4 | 0.786 | 0/4 | 0.873 | 0.961
square (trial) | 0.962 | 1/4 | 0.703 | 1/4 | 0.785 | 0/4 | 0.872 | 0.959
full (trial) | 0.962 | 1/4 | 0.704 | 1/4 | 0.786 | 0/4 | 0.873 | 0.959
quadratic (trial) | 0.908 | 0/4 | 0.640 | 1/4 | 0.712 | 1/4 | 0.749 | 0.792
gaussian (trial) | 0.899 | 0/4 | 0.628 | 1/4 | 0.714 | 1/4 | 0.729 | 0.797
finite (trial) | 0.926 | 0/4 | 0.635 | 0/4 | 0.744 | 0/4 | 0.738 | 0.838
progress (trial) | 0.895 | 0/4 | 0.618 | 1/4 | 0.689 | 1/4 | 0.714 | 0.772
season (trial) | 0.892 | 1/4 | 0.610 | 1/4 | 0.688 | 1/4 | 0.700 | 0.774
reserve (trial) | 0.914 | 1/4 | 0.623 | 0/4 | 0.707 | 0/4 | 0.718 | 0.800
reservoir (trial) | 1.190 | 0/4 | 0.721 | 0/4 | 0.776 | 1/4 | 0.895 | 0.936
skin (trial) | 1.173 | 0/4 | 0.726 | 0/4 | 0.723 | 1/4 | 0.930 | 0.824
historic (trial) | 1.184 | 0/4 | 0.720 | 0/4 | 0.769 | 1/4 | 0.894 | 0.920
neighbor (trial) | 0.926 | 0/4 | 0.677 | 0/4 | 0.735 | 1/4 | 0.831 | 0.868
similarity (trial) | 0.908 | 0/4 | 0.662 | 0/4 | 0.733 | 1/4 | 0.821 | 0.876
joint (trial) | 0.915 | 0/4 | 0.665 | 0/4 | 0.729 | 1/4 | 0.822 | 0.866
proportion (trial) | 1.140 | 0/4 | 0.703 | 0/4 | 0.691 | 1/4 | 0.869 | 0.787
area (trial) | 1.152 | 0/4 | 0.696 | 0/4 | 0.718 | 1/4 | 0.849 | 0.833
threshold (trial) | 1.174 | 0/4 | 0.701 | 0/4 | 0.735 | 1/4 | 0.852 | 0.863
spread (trial) | 0.920 | 1/4 | 0.627 | 1/4 | 0.700 | 1/4 | 0.723 | 0.798
weekly (trial) | 0.886 | 1/4 | 0.610 | 2/4 | 0.674 | 2/4 | 0.694 | 0.753
fortnight (primary) | 0.872 | 1/4 | 0.606 | 1/4 | 0.668 | 2/4 | 0.690 | 0.745
one (trial) | 0.926 | 0/4 | 0.662 | 0/4 | 0.705 | 1/4 | 0.798 | 0.807
three (trial) | 0.902 | 0/4 | 0.640 | 0/4 | 0.714 | 1/4 | 0.754 | 0.821
seven (secondary) | 0.893 | 0/4 | 0.628 | 0/4 | 0.727 | 1/4 | 0.729 | 0.845
outlet (trial) | 1.102 | 0/4 | 1.001 | 0/4 | 0.919 | 0/4 | 1.237 | 1.093
volume (trial) | 1.249 | 0/4 | 1.125 | 0/4 | 1.045 | 0/4 | 1.450 | 1.308
departure (trial) | 1.425 | 0/4 | 1.282 | 0/4 | 1.185 | 0/4 | 1.689 | 1.533
volume_safe (trial) | 0.950 | 1/4 | 0.699 | 1/4 | 0.775 | 1/4 | 0.864 | 0.934
season_safe (secondary) | 0.885 | 1/4 | 0.610 | 1/4 | 0.687 | 1/4 | 0.700 | 0.772
pressure_safe (trial) | 0.909 | 0/4 | 0.682 | 0/4 | 0.690 | 1/4 | 0.839 | 0.785

## Flow in m³/s

Model | 2023 | Checks | 2024 | Checks | 2026 | Checks | Day 14 in 2024 | Day 14 in 2026
---|---:|---:|---:|---:|---:|---:|---:|---:
hold (control) | 34.657 | — | 61.155 | — | 27.160 | — | 73.474 | 41.702
mean (control) | 35.592 | — | 61.508 | — | 27.719 | — | 73.800 | 42.267
seasonal (control) | 37.622 | — | 67.178 | — | 34.999 | — | 83.274 | 50.394
repeat (trial) | 45.000 | 0/4 | 65.451 | 0/4 | 35.403 | 0/4 | 73.800 | 42.267
damp (trial) | 35.003 | 0/4 | 61.768 | 0/4 | 27.045 | 0/4 | 73.908 | 41.631
median (trial) | 36.240 | 1/4 | 63.014 | 0/4 | 25.679 | 0/4 | 74.974 | 39.560
add (trial) | 36.117 | 1/4 | 61.680 | 0/4 | 26.755 | 2/4 | 73.861 | 40.226
ratio (trial) | 37.933 | 1/4 | 61.930 | 0/4 | 26.901 | 3/4 | 74.194 | 40.319
common (trial) | 36.068 | 1/4 | 61.679 | 0/4 | 26.736 | 2/4 | 73.860 | 40.202
delay (trial) | 35.810 | 0/4 | 61.577 | 0/4 | 28.096 | 0/4 | 73.751 | 42.565
channel (secondary) | 33.716 | 1/4 | 61.195 | 1/4 | 25.454 | 0/4 | 72.546 | 37.435
paired (trial) | 36.006 | 0/4 | 61.327 | 1/4 | 27.012 | 1/4 | 72.980 | 40.289
quadratic (trial) | 35.269 | 0/4 | 62.364 | 0/4 | 26.558 | 0/4 | 75.119 | 40.112
gaussian (trial) | 35.470 | 0/4 | 62.711 | 0/4 | 26.811 | 0/4 | 75.902 | 40.622
finite (trial) | 35.790 | 0/4 | 62.637 | 0/4 | 27.496 | 0/4 | 75.317 | 41.687
operator (trial) | 33.991 | 1/4 | 60.678 | 0/4 | 25.541 | 0/4 | 72.004 | 38.174
calendar (trial) | 35.381 | 0/4 | 61.040 | 0/4 | 27.014 | 0/4 | 72.882 | 40.773
incline (trial) | 35.130 | 2/4 | 61.800 | 0/4 | 26.309 | 1/4 | 73.830 | 40.552
neighbor (trial) | 36.419 | 0/4 | 62.042 | 0/4 | 27.966 | 0/4 | 74.007 | 41.250
similarity (trial) | 36.346 | 1/4 | 61.961 | 0/4 | 27.610 | 0/4 | 73.755 | 40.790
joint (trial) | 36.185 | 1/4 | 61.920 | 0/4 | 27.711 | 0/4 | 73.801 | 41.033
proportion (trial) | 34.595 | 1/4 | 60.962 | 0/4 | 25.697 | 0/4 | 72.207 | 38.081
area (trial) | 35.263 | 0/4 | 61.178 | 0/4 | 26.501 | 0/4 | 72.777 | 39.627
threshold (trial) | 35.820 | 0/4 | 61.488 | 0/4 | 26.930 | 0/4 | 73.577 | 40.446
spread (trial) | 35.856 | 0/4 | 61.588 | 0/4 | 27.825 | 0/4 | 73.690 | 42.080
weekly (trial) | 35.769 | 0/4 | 61.587 | 0/4 | 27.828 | 0/4 | 73.750 | 42.094
fortnight (trial) | 35.644 | 0/4 | 61.611 | 0/4 | 27.720 | 0/4 | 73.785 | 41.902
one (trial) | 34.351 | 1/4 | 61.554 | 0/4 | 26.224 | 0/4 | 73.603 | 39.111
three (trial) | 34.462 | 1/4 | 61.628 | 0/4 | 26.617 | 0/4 | 73.875 | 39.767
seven (trial) | 34.523 | 1/4 | 61.625 | 0/4 | 26.932 | 0/4 | 73.986 | 40.302
outlet (trial) | 34.477 | 0/4 | 60.654 | 1/4 | 25.334 | 0/4 | 71.345 | 38.323
volume (trial) | 34.797 | 0/4 | 61.159 | 0/4 | 26.744 | 0/4 | 72.567 | 40.987
departure (secondary) | 33.781 | 0/4 | 61.019 | 1/4 | 26.022 | 0/4 | 71.932 | 39.382
local (trial) | 33.768 | 1/4 | 61.367 | 0/4 | 25.392 | 0/4 | 73.082 | 37.609
local_cycle (trial) | 33.901 | 2/4 | 61.459 | 0/4 | 25.478 | 0/4 | 73.242 | 37.758
local_average (primary) | 33.388 | 2/4 | 61.174 | 0/4 | 25.246 | 1/4 | 72.683 | 37.300

All years share regional weather information with prior tests. Model names map to the [method guide](methods.md). [2023 summary](summary-2023.json) · [2024 summary](summary-2024.json) · [2026 summary](summary-2026.json)
