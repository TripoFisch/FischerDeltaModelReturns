# Water-quality errors by location

The [study](README.md) uses the earliest eligible restart for each measured time. Errors are root mean squares, so smaller numbers are closer to the gauge. The two Port Chicago rows are distinct gauges. BDL did not meet the depth contrast test. Pier 15 requires two surrounding forecast hours to match its clock.

## Earlier raw water fields

Temperatures are in °C and salinities in psu. The last column uses the contemporaneous source field as a hindsight check. It was withheld from the forecast.

| Site | Quantity | Readings | Hold node | Repeat node | Hold box | Repeat box | Storage | Counterflow | Projected | Hindsight |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 9414750 · Alameda (NOAA) | temperature | 284 | 0.736 | 0.728 | 0.727 | 0.724 | 1.468 | 1.555 | 1.365 | 0.538 |
| 9414863 · Richmond (NOAA) | temperature | 284 | 0.786 | 0.659 | 0.578 | 0.478 | 1.039 | 1.074 | 0.868 | 0.318 |
| 9415144 · Port Chicago (NOAA) | temperature | 284 | 2.539 | 2.598 | 2.406 | 2.416 | 2.296 | 2.297 | 2.397 | 1.880 |
| CLL · Collinsville | temperature | 284 | 0.950 | 1.420 | 1.585 | 1.887 | 1.802 | 1.800 | 1.984 | 0.988 |
| GZL · Grizzly Bay | temperature | 284 | 1.745 | 1.784 | 1.793 | 1.804 | 2.304 | 2.340 | 2.571 | 1.209 |
| HUN · Hunter Cut at Montezuma Slough | temperature | 284 | 1.859 | 1.832 | 1.336 | 1.297 | 1.247 | 1.246 | 2.167 | 1.164 |
| MAL · Sacramento River at Mallard Island | temperature | 284 | 1.967 | 2.263 | 1.934 | 2.206 | 1.952 | 1.952 | 2.095 | 1.532 |
| MRZ · Martinez | temperature | 284 | 2.505 | 2.405 | 2.420 | 2.366 | 2.440 | 2.442 | 2.444 | 1.806 |
| PCT · Port Chicago | temperature | 284 | 2.728 | 2.829 | 2.568 | 2.626 | 2.466 | 2.466 | 2.583 | 2.115 |
| SCQC1 · China Camp (SF Bay estuarine reserve) | temperature | 274 | 1.217 | 2.003 | 1.187 | 1.566 | 2.889 | 3.001 | 2.543 | 1.116 |
| SCQC1 · China Camp (SF Bay estuarine reserve) | salinity | 274 | 8.058 | 8.394 | 7.944 | 8.216 | 8.611 | 8.670 | 8.534 | 8.282 |
| exploratorium-seabird · Exploratorium, Pier 15 (CeNCOOS) | temperature | 269 | 0.792 | 0.923 | 0.392 | 0.560 | 0.606 | 0.745 | 0.728 | 0.553 |
| exploratorium-seabird · Exploratorium, Pier 15 (CeNCOOS) | salinity | 269 | 2.130 | 2.288 | 1.737 | 1.940 | 1.920 | 2.072 | 2.145 | 2.354 |

## Recent receipts

The station mean and latest reading controls use only an earlier published record. The adjusted repetition, supply, and both return rules share the same shift or ratio. The last column is the heat test for temperature and the freshwater substitution for salinity. Pier 15 has no eligible recent history.

| Station | Quantity | Readings | Earlier mean | Last reading | Adjusted repeat | Adjusted exchange | Latest parcel first | Net return | Heat or freshwater |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 9414750 | temperature | 284 | 0.801 | 0.848 | 0.798 | 1.452 | 1.453 | 1.117 | 1.478 |
| 9414863 | temperature | 284 | 0.605 | 0.609 | 0.903 | 1.138 | 1.131 | 0.677 | 1.239 |
| 9415144 | temperature | 284 | 0.580 | 0.980 | 0.699 | 0.567 | 0.566 | 0.565 | 0.595 |
| CLL | temperature | 284 | 0.606 | 0.818 | 0.403 | 0.676 | 0.675 | 0.678 | 0.722 |
| GZL | temperature | 284 | 0.696 | 0.621 | 0.671 | 1.397 | 1.396 | 1.530 | 1.382 |
| HUN | temperature | 284 | 0.477 | 0.825 | 0.921 | 1.247 | 1.248 | 1.045 | 1.258 |
| MAL | temperature | 284 | 0.531 | 0.810 | 0.576 | 0.452 | 0.452 | 0.446 | 0.531 |
| MRZ | temperature | 284 | 0.548 | 1.123 | 0.543 | 0.586 | 0.586 | 0.559 | 0.559 |
| PCT | temperature | 284 | 0.608 | 0.707 | 0.761 | 0.588 | 0.587 | 0.564 | 0.616 |
| SCQC1 | temperature | 274 | 1.303 | 1.183 | 1.522 | 2.027 | 2.002 | 1.661 | 2.151 |
| SCQC1 | salinity | 274 | 2.079 | 2.840 | 1.917 | 1.965 | 1.967 | 1.989 | 3.338 |

## Delayed reports

This check allows older inputs at each station. Compare rows only within each test since missing reports change support.

| Station | Quantity | Readings | Earlier mean | Last reading | Adjusted repeat | Adjusted exchange | Latest parcel first | Net return |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 9414750 | temperature | 284 | 0.801 | 0.848 | 0.805 | 1.460 | 1.462 | 1.125 |
| 9414863 | temperature | 284 | 0.612 | 0.609 | 0.911 | 1.146 | 1.140 | 0.684 |
| 9415144 | temperature | 284 | 0.608 | 0.980 | 0.736 | 0.596 | 0.595 | 0.594 |
| CLL | temperature | 284 | 0.636 | 0.818 | 0.403 | 0.716 | 0.716 | 0.719 |
| GZL | temperature | 284 | 0.695 | 0.621 | 0.670 | 1.396 | 1.395 | 1.528 |
| HUN | temperature | 284 | 0.482 | 0.825 | 0.932 | 1.259 | 1.260 | 1.056 |
| MAL | temperature | 284 | 0.548 | 0.810 | 0.594 | 0.466 | 0.466 | 0.460 |
| MRZ | temperature | 284 | 0.559 | 1.123 | 0.556 | 0.600 | 0.600 | 0.572 |
| PCT | temperature | 284 | 0.605 | 0.707 | 0.756 | 0.583 | 0.583 | 0.560 |
| SCQC1 | temperature | 274 | 1.260 | 1.183 | 1.523 | 2.028 | 2.003 | 1.663 |
| SCQC1 | salinity | 274 | 2.113 | 2.840 | 1.940 | 1.985 | 1.987 | 2.011 |
| exploratorium-seabird | temperature | 245 | 0.365 | 0.317 | 0.718 | 0.518 | 0.513 | 0.335 |
| exploratorium-seabird | salinity | 245 | 1.049 | 1.439 | 0.725 | 0.812 | 0.819 | 0.987 |
