# What an autumn water-temperature curve can tell us

Four registered studies on 27 December 2026. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs. Only two November starts support the annual comparison. Both estimates stay in research.

## How much evidence is there?

The same twelve thermometers used in [the first temperature study](../bay_thermometers_20261227/README.md) were checked at eight starts. The first samples in this archive date to November 26, 2025 UTC. May 15, June 15, July 15, August 15, September 3 and October 3, 2026 lacked enough history across all quarters to fit the annual cycle. On November 2, five inflows and four interior sites qualified. On November 19 all twelve qualified. None of the 96 attempts had enough training data with stored receipt times at or before issue, even for the shorter weekly fit. Stored write times may have been replaced. These are historical estimates based on measurement times. We cannot verify operational availability.

There were 615 inflow and 628 interior station-days for the short-cycle controls, including partial days with at least 18 occupied hours. The annual models share 149 and 133 station-days respectively. Each station-day gets equal weight. The storm window ends on December 3 at 08 UTC, 332 hours after issue. Earlier cases have 336 hours. The previously scored September, October and November 2 inputs matched exactly on 20,610, 17,893 and 19,279 records.

## Second week

The table gives mean absolute error / RMS in °C, on the same days at each group.

| Forecast | 77 inflow days | 70 interior days |
| --- | ---: | ---: |
| Hold last 25-hour mean | 0.929 / 1.084 | 1.338 / 1.464 |
| Hold last thermometer reading | 0.790 / 0.921 | 0.983 / 1.109 |
| Daily and M2 changes | 0.832 / 0.954 | 1.055 / 1.175 |
| Annual change alone | 0.691 / 0.914 | 0.456 / 0.560 |
| Short cycles plus annual change | 0.645 / 0.848 | 0.464 / 0.583 |
| Above with fading anomaly | 0.515 / 0.631 | 0.514 / 0.626 |

The annual increment follows a fitted yearly sine and cosine from a station's own earlier daily temperatures. The memory model also reduces the residual between today's temperature and those cycles. Its day-to-day persistence ranged from 0.790 to 0.990. A post-issue sentinel did not change any predictions. On day 14 persistence, combined cycles and fading anomaly gave absolute errors of 1.012, 0.734 and 0.527 at the inflows and 1.112, 0.409 and 0.436 inside.

Only half the required four starts had adequate annual support. Against holding, combined cycles increased all-days RMS by 9.7% at LIS and 28.3% at Vernalis. Fading anomalies hurt interior week-two errors against combined cycles. None of the annual estimates fell outside the training temperature range. Outside the smaller annual panel, large Freeport errors merit a separate [station check](../bay_freeport_heat_20261227/README.md).

## Do the temperature flags improve?

Apply only the inclusive temperature intervals in the regional fishing configuration to paired daily means. The green sturgeon check uses 11.9–21.9 °C. The white sturgeon flag uses the historical catch range of 9–24 °C. These are tests of inputs. Salinity and other requirements are separate and no fish observations were scored.

In the annual inflow panel the green flag missed 13 of 30 outside days for holding, combined cycles and the memory model. Combined cycles produced 14 false outside flags versus nine from holding or relaxing the anomaly. Inside the Delta there were only seven outside days and all seven were missed by holding, combined cycles and the memory model. There were no outside white sturgeon days in either annual panel. The broader eight-start short-cycle panel also showed no general flag advantage. The full report gives balanced errors where both states occur.

## Reproduction

With the project Python environment and NumPy use `PYTHONPATH=python python -B tools/validation/bay_thermal_year_20261227/verify.py` from the model root. Keep the neighboring station studies and original fishing settings in place. To repeat collection run `thermometers.py /srv/fdmr-compute/salinity/nov19-frozen/gauges.sqlite` in an empty research folder with read-only access to the original historical snapshot. The first column in each array is UTC seconds, followed by temperature and the recorded receipt time. The receipt gives hashes and exact cutoffs. The audit includes each daily score and both availability tests.

The guest extraction took one second, peak 47,644,672 bytes. The primary study used three seconds and 50,708,480 bytes. Both machines reproduced the scores. The guest verification and 77 regression checks took six seconds and peaked at 102,424,576 bytes.
