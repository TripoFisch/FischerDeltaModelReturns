# Matched errors for the six Delta replays

## What happens when both backup gauges drift?

Average paired RMSE changes in percent across all supported gauges. Negative means lower error. The worst loss covers every eligible station, start and forecast interval. The stress tests change only the initial readings at the backup pair. An extreme shift can turn an update off.

| Method | Gauge shift | Full | Week two | Largest loss | Broad checks |
|---|---:|---:|---:|---:|---|
| Shared discrepancy | -10% | -1.655 | -1.037 | 9.91 | Fail |
| Shared discrepancy | -3% | -1.224 | -0.753 | 6.13 | Fail |
| Shared discrepancy | 0% | -0.996 | -0.613 | 4.34 | Pass |
| Shared discrepancy | +3% | -0.759 | -0.471 | 3.38 | Pass |
| Shared discrepancy | +10% | -0.254 | -0.175 | 0.93 | Pass |
| Recent trend | -10% | -1.656 | -1.043 | 9.52 | Fail |
| Recent trend | -3% | -1.232 | -0.776 | 5.26 | Fail |
| Recent trend | 0% | -1.025 | -0.653 | 4.07 | Pass |
| Recent trend | +3% | -0.790 | -0.513 | 3.39 | Pass |
| Recent trend | +10% | -0.365 | -0.248 | 1.81 | Pass |
| Calibration allowance | -10% | -1.528 | -0.950 | 8.78 | Fail |
| Calibration allowance | -3% | -1.003 | -0.617 | 4.40 | Pass |
| Calibration allowance | 0% | -0.759 | -0.471 | 3.38 | Pass |
| Calibration allowance | +3% | -0.504 | -0.324 | 2.68 | Pass |
| Calibration allowance | +10% | -0.103 | -0.074 | 0.02 | Pass |
| Three days agree | -10% | -1.407 | -0.846 | 9.51 | Fail |
| Three days agree | -3% | -0.898 | -0.527 | 6.12 | Fail |
| Three days agree | 0% | -0.639 | -0.378 | 4.33 | Pass |
| Three days agree | +3% | -0.393 | -0.231 | 2.59 | Pass |
| Three days agree | +10% | +0.000 | +0.000 | 0.00 | Pass |

## Seven forecast intervals

Calibration allowance compared to the earlier western Delta start. Each comparison to holding uses its own matched subset. Upper rows include every station, lower rows the eight excluded from initialization.

| Stations | Interval | Pairs | With holding | Earlier wins | New wins | Mean change | Median change |
|---|---|---:|---:|---:|---:|---:|---:|
| all | whole | 233 | 231 | 95 | 96 | -0.759% | +0.000% |
| all | d1-2 | 229 | 229 | 65 | 65 | -1.648% | +0.000% |
| all | d3-5 | 230 | 230 | 88 | 88 | -1.091% | +0.000% |
| all | d6-10 | 233 | 231 | 104 | 105 | -0.702% | +0.000% |
| all | d11-14 | 233 | 231 | 105 | 105 | -0.380% | +0.000% |
| all | week2 | 233 | 231 | 104 | 104 | -0.471% | +0.000% |
| all | d14 | 220 | 218 | 113 | 113 | -0.313% | +0.000% |
| held | whole | 48 | 48 | 23 | 23 | -0.883% | +0.000% |
| held | d1-2 | 47 | 47 | 20 | 20 | -2.549% | +0.000% |
| held | d3-5 | 48 | 48 | 20 | 20 | -1.301% | +0.000% |
| held | d6-10 | 48 | 48 | 26 | 26 | -0.576% | +0.000% |
| held | d11-14 | 48 | 48 | 22 | 22 | -0.268% | +0.000% |
| held | week2 | 48 | 48 | 23 | 23 | -0.336% | +0.000% |
| held | d14 | 44 | 44 | 22 | 22 | -0.250% | +0.000% |

## Every conductivity station

Counts refer to available observations across starts. Each error is the median of the eligible full-run errors, in microsiemens per centimeter. The percent change is the mean of paired percentage changes. An asterisk identifies a station excluded from initial corrections. Missing data have no score.

| Station | Readings | Missing | Starts | Earlier error | New error | Mean change | Wins over holding |
|---|---:|---:|---:|---:|---:|---:|---:|
| OH4 | 3,588 | 4,460 | 4 | 88.02 | 83.05 | -1.984% | 0/3 |
| VCU | 7,922 | 126 | 6 | 68.43 | 63.80 | -5.493% | 1/6 |
| Old R at Bacon Island * | 7,022 | 1,026 | 6 | 94.36 | 87.47 | -3.016% | 1/6 |
| Middle R at Middle River * | 6,981 | 1,067 | 6 | 52.12 | 50.07 | -3.736% | 1/6 |
| San Joaquin R at Prisoners Point * | 7,051 | 997 | 6 | 47.25 | 47.15 | -0.245% | 2/6 |
| Sacramento R at Port Chicago * | 7,194 | 854 | 6 | 2431.48 | 2431.49 | +0.000% | 6/6 |
| Sacramento R at Collinsville * | 7,936 | 112 | 6 | 1318.29 | 1318.26 | -0.001% | 5/6 |
| Sacramento R at Emmaton * | 7,908 | 140 | 6 | 913.30 | 913.28 | -0.003% | 2/6 |
| San Joaquin R at Antioch * | 7,680 | 368 | 6 | 1236.39 | 1236.39 | -0.003% | 3/6 |
| San Joaquin R at Jersey Point * | 8,042 | 6 | 6 | 342.91 | 342.47 | -0.062% | 3/6 |
| Holland Cut near Bethel Island | 7,904 | 144 | 6 | 95.46 | 94.95 | -1.436% | 3/6 |
| Sacramento R at Mallard Island | 6,713 | 1,335 | 6 | 1113.06 | 1113.06 | -0.000% | 6/6 |
| Grizzly Bay | 7,607 | 441 | 6 | 891.31 | 891.31 | +0.000% | 6/6 |
| Hunter Cut at Montezuma Slough | 6,970 | 1,078 | 6 | 1785.35 | 1785.34 | -0.000% | 6/6 |
| Montezuma Slough at Beldon Landing | 0 | 8,048 | 0 | N/A | N/A | N/A | N/A |
| Montezuma Slough at Roaring River | 7,041 | 1,007 | 6 | 1229.23 | 1229.24 | +0.001% | 3/6 |
| Montezuma Slough at National Steel | 6,716 | 1,332 | 5 | 982.67 | 982.67 | +0.000% | 3/5 |
| Sacramento R near Sherman Island | 6,711 | 1,337 | 5 | 795.89 | 795.65 | -0.007% | 3/5 |
| Threemile Slough at San Joaquin R | 6,719 | 1,329 | 5 | 537.27 | 537.26 | -0.013% | 0/5 |
| Sacramento R at Rio Vista Bridge | 7,051 | 997 | 6 | 126.98 | 126.97 | -0.028% | 0/6 |
| Cache Slough at Liberty Island | 8,025 | 23 | 6 | 16.36 | 16.36 | +0.000% | 1/6 |
| Georgiana Slough at Sacramento R | 8,045 | 3 | 6 | 7.08 | 7.08 | -0.000% | 4/6 |
| Sacramento R at Hood | 7,051 | 997 | 6 | 7.63 | 7.63 | +0.000% | 3/6 |
| False River near Oakley | 7,910 | 138 | 6 | 256.76 | 256.11 | -0.113% | 4/6 |
| Dutch Slough at Jersey Island | 7,924 | 124 | 6 | 164.00 | 163.18 | -0.223% | 1/6 |
| Turner Cut near Holt | 7,926 | 122 | 6 | 39.50 | 39.48 | -0.013% | 1/6 |
| Victoria Island | 6,697 | 1,351 | 5 | 71.52 | 69.90 | -5.398% | 1/5 |
| West Canal at Clifton Court Intake | 6,703 | 1,345 | 5 | 97.36 | 86.01 | -3.787% | 1/5 |
| Old R at Clifton Court Intake | 6,717 | 1,331 | 5 | 88.22 | 78.76 | -3.472% | 1/5 |
| Old R upstream of Mountain House Creek | 6,717 | 1,331 | 5 | 160.93 | 160.76 | -0.170% | 2/5 |
| Old R above Doughty Cut | 6,713 | 1,335 | 5 | 110.46 | 110.46 | +0.000% | 3/5 |
| Union Island | 6,719 | 1,329 | 5 | 104.65 | 104.65 | +0.000% | 3/5 |
| Old R near Tracy | 6,984 | 1,064 | 6 | 108.99 | 108.99 | -0.000% | 1/6 |
| Old R at Tracy Wildlife Association | 6,549 | 1,499 | 5 | 120.50 | 120.50 | -0.000% | 1/5 |
| Doughty Cut above Grant Line Canal | 6,695 | 1,353 | 5 | 124.26 | 124.26 | +0.000% | 1/5 |
| Grant Line Canal East | 5,819 | 2,229 | 5 | 103.92 | 103.92 | +0.000% | 1/4 |
| Grant Line Canal | 7,031 | 1,017 | 6 | 127.83 | 127.83 | -1.419% | 4/6 |
| Middle R at Undine Road | 6,711 | 1,337 | 5 | 131.37 | 131.37 | +0.000% | 3/5 |
| Middle R at Tracy Blvd | 6,699 | 1,349 | 5 | 198.81 | 200.52 | -1.965% | 0/5 |
| Tom Paine Slough near Pescadero | 6,719 | 1,329 | 5 | 438.42 | 438.42 | -0.000% | 2/5 |
| San Joaquin R at Mossdale Bridge | 7,051 | 997 | 6 | 105.44 | 105.44 | +0.000% | 2/6 |
| San Joaquin R at Garwood Bridge | 6,681 | 1,367 | 5 | 120.74 | 120.74 | +0.000% | 1/5 |
| Rough and Ready Island | 6,719 | 1,329 | 5 | 216.89 | 216.89 | +0.000% | 1/5 |

## Error at the four discharge stations

Values are averages of the six individual RMSEs in cubic metres per second. Corrected is a station estimate. Hydraulic fluxes remain unchanged.

| Station | Days | Raw | Corrected | Joint wins | Wins over holding |
|---|---|---:|---:|---:|---:|
| Old R at Bacon Island | five | 57.40 | 55.84 | 6/6 | 5/5 |
| Old R at Bacon Island | full | 59.50 | 58.32 | 6/6 | 5/5 |
| Middle R at Middle River | five | 128.89 | 128.89 | 0/6 | 6/6 |
| Middle R at Middle River | full | 138.08 | 138.08 | 0/6 | 6/6 |
| Threemile Slough at San Joaquin R | five | 212.76 | 64.44 | 6/6 | 6/6 |
| Threemile Slough at San Joaquin R | full | 225.56 | 63.69 | 6/6 | 6/6 |
| Sacramento R at Rio Vista Bridge | five | 615.56 | 614.74 | 0/6 | 6/6 |
| Sacramento R at Rio Vista Bridge | full | 640.15 | 638.75 | 2/6 | 6/6 |
