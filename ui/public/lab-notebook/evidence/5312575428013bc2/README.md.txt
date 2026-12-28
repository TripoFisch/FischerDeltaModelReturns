# An unusual July reading at Freeport

Three registered experiments on 27 December 2026. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the earlier local watershed repairs. The paired record explains a large part of the July error. No readings or operational rules were changed.

## What the thermometers recorded

CDEC FPT and USGS 11447650 both report water temperature in °C at Freeport. From April 1 at 07 UTC through December 3 at 08 UTC in 2026, we kept all 23,621 USGS readings and paired 20,539 timestamps exactly. Only 65 pairs differed by more than 3 °C. All came from the same episode, July 14 at 20:45 to July 15 at 13:00 UTC. CDEC stayed at 6.39 °C and USGS averaged 21.46 °C. At the July 15 issue USGS read 21.5 °C. CDEC returned to 21.5 °C by 13:15. No USGS hourly step exceeded 3 °C. We do not know the cause of this disagreement. The feeds may share instrumentation.

## Does a recent median help?

We used the same eight starts, station groups, maximum 14-day windows and measurement-time limits as [the annual comparison](../bay_thermal_year_20261227/README.md). Each day with at least 18 occupied hours counts once. The table gives mean absolute error and RMS in °C on 83 Freeport station-days.

| Initial estimate | Mean absolute error | RMS |
| --- | ---: | ---: |
| Last reading | 3.257 | 6.301 |
| Previous 25-hour mean | 2.077 | 3.346 |
| Six-hour median | 3.247 | 6.301 |
| Six-hour median residual with daily and tidal changes | 3.166 | 6.060 |

Against USGS the last and residual estimates gave 6.332 and 6.086 °C RMS. On the first day across interior sites the latest reading gave 0.244 and 0.328 °C. Adding cycles to the latest reading gave 0.184 and 0.240. Using the recent median residual gave 0.196 and 0.252. BDL lost 15.4% in all-day mean absolute error. A six-hour median cannot fix a longer disagreement.

## What if we flag a large step?

We tried every six hours from May 15 at 00 UTC, after a week of history, plus the original starts. From 813 scheduled times per site there were 9,089 usable issues with 755,834 following readings. Ten last readings differed from their prior 25-hour median by more than 3 °C, five at FPT, three at VER and two at MRZ across six days. Substituting the median worsened five. Mean absolute error and RMS rose from 4.08 and 7.01 to 5.56 and 8.49 °C when flagged and from 0.398 and 0.680 to 0.400 and 0.698 °C overall.

On July 15 at 18 UTC the latest CDEC value of 21.72 °C agreed closely with USGS at 21.6 °C. The median was still 6.39 °C. Using it would have raised the next day's mean absolute error from 0.27 to 15.41 °C. Keep the measurements and test paired warnings separately. Receipt times cannot establish historical live availability. No outside forecast shared these issues.

## Reproduction

From the model root with the project Python environment run `PYTHONPATH=python python -B tools/validation/bay_freeport_heat_20261227/verify.py`. Keep the neighboring temperature studies. To re-extract in an empty bounded research folder run `python -B station.py /srv/fdmr-compute/salinity/nov19-frozen/gauges.sqlite` using the original read-only archive. Compare the receipt and raw array. The first export stopped on a NumPy integer in the JSON receipt. A clean extraction with a native integer took less than one second and peaked at 27,967,488 bytes. Desktop and guest reproduced the scores. Guest verification and 91 regression tests used six seconds and peaked at 101,036,032 bytes.