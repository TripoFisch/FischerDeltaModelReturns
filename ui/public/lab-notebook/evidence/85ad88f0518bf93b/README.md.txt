# How much of the tide did each sensor measure?

A station with an uninterrupted hourly record could be excluded from the salt update because a different station was reporting every 15 minutes. Measuring coverage separately in hours fixes that issue in a controlled test. The change reproduced the original, complete schedules exactly. It did not consistently improve prediction errors when half the stations were reduced to hourly reporting. Keep the independent-hour method in research.

## Conductivity at the eight stations excluded from the update

Errors are absolute differences in daily means in µS/cm. Each qualifying station-day gets one vote. The last two columns use the same reduced input, keeping only the reading on the hour for odd-numbered input gauges starting at index zero. The output and verification clocks never change.

| Start | Days across sites | No update | Original full data | Independent hours, full data | Last reading | Original reduced | Independent hours, reduced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| September 18 | 112 | 819.75 | 577.08 | 577.08 | 309.93 | 589.16 | 576.99 |
| October 18 | 112 | 591.13 | 581.55 | 581.55 | 499.33 | 568.57 | 581.56 |
| November 17 | 110 | 523.13 | 538.76 | 538.76 | 586.85 | 533.61 | 538.76 |

The original full run beat the last reading only in November on daily means, and lost to the free run that month. At the actual measurement times the full run beat holding in all three periods. Quarter-hour RMS errors were 1058, 1357 and 1257 versus 1544, 1786 and 1793 µS/cm. Holding a snapshot misses the rise and fall of a tide even when it estimates the daily average well.

Under reduced reporting, counting occupied hours raised the number of accepted input stations from 18 to 34, 33 and 34. The average absolute quarter-hour departure from the full trajectory fell from 20.60 to 0.19, 42.08 to 0.14 and 19.48 to 0.04 µS/cm. This shows why reproducing a full observation analysis and matching reality are different tests.

Some gauges got worse. At Prisoners Point in September daily error rose from 6.79 to 7.87. In October Collinsville rose from 783 to 864, Antioch from 172 to 210 and Jersey Point from 34 to 61. In November Antioch rose from 305 to 337 and Jersey Point from 232 to 251. The first two days in October worsened by about 6%.

## How to repeat the checks

Use the local Sturgeon 2.1.2 checkout at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the December 27 watershed fixes. Use Python 3.11 or later with NumPy and the project Python packages on the module path. From this directory run `python -B verify.py`. This recomputes the short clock checks and scores against the [archived operator comparisons](../salinity_operator/README.md). The original compressed evidence remains in its own directory. Its file and member digests are checked before use. The time of each reading and the original one-hour freshness limit for persistence are preserved.

For a fresh extraction use an empty working directory on the isolated research guest, the offline native build and `frozen-20261204` package from the [four-event study](../bay_antioch_20261227/README.md). Check the frozen materialization manifest before and after. Use `python /path/to/advance.py /path/to/frozen-20261204 sep18` and repeat with `reserved_oct18` and `storm_nov17`. The older file name reflects an earlier reservation. The published plan and results already used all three periods. No new protected test was opened.

The free and originally initialized forecasts must reproduce all archived values at the input and withheld sites on their exact clocks, along with the simulated water, initial state and target readings. When the state after analysis is identical, only one deterministic trajectory is needed. Separate the analysis inventory change from transport. Archive quality-equivalent inventory, measured as conductivity times volume, cannot be read as mass in kilograms. See the three JSON receipts for the gauges, accepted readings, exclusions, time coverage, changes of inventory, control identities and residuals. Each corresponding NPZ contains the eight withheld forecasts at quarter-hour intervals. Read `reporting.json` for errors by lead and station, with held-reading comparisons restricted to common support.

These are 336-hour replays at 08 UTC with seven days of prior simulation. They include historical boundary forcing supplied after the start, and readings may have been revised. Artificial hourly reporting is a sensitivity test. None of these tests measures issued skill. A matching DSM2 result with this same experiment was unavailable.

Three single-threaded workers took 399 seconds and peaked at 3,190,992,896 bytes combined. All 53 inputs passed their checks before and after. All data and settings remained local. No live update was enabled.
