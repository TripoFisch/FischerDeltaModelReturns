# Can we anticipate tomorrow’s water temperature?

December 27, 2026 · Historical Bay and Delta study

**The short-range signal repeated across all three earlier periods.** Starting from the latest thermometer reading and predicting the change in its daily and lunar cycles reduced first-day absolute error at the six inflows from 0.386 to 0.257 °C against holding the latest reading. At six interior sites it fell from 0.254 to 0.192 °C. The same method lost to holding in both groups on day 14. We retained these estimates for further testing only.

## What the archive can support

The salinity archive contained zero temperature measurements for the selected gauges. We recorded those failed checks, then registered a second test on the same dates using the larger November storm archive. That recovered 846 of 954 possible first-day comparisons at the inflows and 817 of 954 inside the Delta. A comparison here means one thermometer at one start. No site and issue pair had a qualifying training history with receipt times confirming arrival by issue. The database can overwrite the time a measurement was stored.

These numbers therefore describe **historical estimates using measurement times**. We cannot establish what was available to an operator at issue time. No same-issue competing temperature forecast was available. We tested local thermometers, including inputs that a channel model could use. These scores do not establish the temperature between stations or a fish response.

## The first 24 hours

We used the [previous November method](../bay_section_20261227/README.md) unchanged. Every six hours in three two-week windows we fitted a 24-hour cycle and a 12.4206-hour lunar cycle to the preceding seven days. The fitted slope is used only to separate drift from cycles during training. Starting with the most recent observation, we added the change in the two waves from its actual timestamp to each target.

| Thermometers | Start of window | Site and issue pairs | Hold 25-hour mean | Hold latest reading | Predict the change |
| --- | --- | ---: | ---: | ---: | ---: |
| Inflows | Sep 3 | 265 | 0.358 | 0.399 | 0.257 |
| Inflows | Oct 3 | 265 | 0.479 | 0.491 | 0.337 |
| Inflows | Nov 2 | 316 | 0.272 | 0.288 | 0.189 |
| Interior | Sep 3 | 318 | 0.293 | 0.292 | 0.208 |
| Interior | Oct 3 | 265 | 0.329 | 0.276 | 0.226 |
| Interior | Nov 2 | 234 | 0.184 | 0.178 | 0.130 |

Values are mean absolute errors in °C. Each eligible station and start gets one vote. The intervals overlap. We required at least three quarters of the hours on each side of the start, a last reading no older than two hours and comparisons on actual observed timestamps. First-day RMS errors for the new method were 0.348 °C at inflows and 0.281 °C inside, against 0.527 and 0.353 for holding. All four start times improved in group-average absolute error, as did each site across its eligible windows.

Vernalis in September, Freeport in October and Old River at Highway 4 in October contributed no starts. In November, Old River supplied only one start and Beldon Landing supplied 21. Missing readings count as missing. Each period still had four or more sites with at least eight starts in each group.

## How far does that help?

For this separate check we started once per event and never restarted during the two weeks. We scored days with at least 18 measured hours. The table shows mean absolute errors in °C. Each day includes 15 eligible station and event pairs at the inputs and 15 or 16 inside. These are just three events. The daily wins provide no general guarantee about lead time.

| Lead day | Inflow mean hold | Inflow last | Inflow trial | Interior mean hold | Interior last | Interior trial |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0.386 | 0.357 | 0.283 | 0.235 | 0.200 | 0.186 |
| 2 | 0.539 | 0.505 | 0.437 | 0.414 | 0.361 | 0.343 |
| 3 | 0.630 | 0.597 | 0.550 | 0.591 | 0.526 | 0.509 |
| 4 | 0.682 | 0.648 | 0.611 | 0.708 | 0.641 | 0.627 |
| 5 | 0.754 | 0.725 | 0.668 | 0.795 | 0.731 | 0.711 |
| 6 | 0.782 | 0.759 | 0.697 | 0.861 | 0.816 | 0.779 |
| 7 | 0.737 | 0.724 | 0.712 | 0.872 | 0.851 | 0.811 |
| 8 | 0.691 | 0.689 | 0.711 | 0.790 | 0.790 | 0.752 |
| 9 | 0.707 | 0.722 | 0.742 | 0.658 | 0.660 | 0.629 |
| 10 | 0.771 | 0.764 | 0.801 | 0.665 | 0.667 | 0.639 |
| 11 | 0.894 | 0.866 | 0.916 | 0.694 | 0.639 | 0.642 |
| 12 | 1.042 | 1.013 | 1.062 | 0.788 | 0.711 | 0.717 |
| 13 | 1.120 | 1.092 | 1.138 | 0.879 | 0.794 | 0.806 |
| 14 | 1.208 | 1.179 | 1.236 | 0.911 | 0.812 | 0.855 |

Both absolute and RMS errors beat both holds on days 1–7 at the inputs and 1–10 inside. Over week two, inflow MAE rose to 0.944 against 0.904 for holding. Freeport, Vernalis and Rough and Ready Island each lost more than 5%. Interior MAE was 0.720 against 0.725. Mallard Island lost about 10%. By day 14 both groups ran too warm. Future tests need weather preserved at issue time.

## Which part helped?

The simpler daily-only version averaged 0.262 °C at the inputs and 0.1925 °C inside on day one. Adding M2 helped overall at the inputs, but worsened the first two periods. Interior RMS error was slightly worse with M2. Substituting an exact 12-hour term raised input MAE to 0.2655 while interior MAE stayed near 0.192. The largest adverse change against M2 was at the Mokelumne input, 36%. Seven days of training do not reliably distinguish nearby tidal and solar frequencies. No universal choice passed the tests.

## Feather River near Gridley

The separate Gridley test starts with the [4.5-hour release travel estimate](../bay_seasons_20261227/README.md). Over 1,137 matched targets at that lead, holding the last temperature missed by 0.423 °C RMS. Carrying the observed change in release temperature reduced that to 0.241. Also repeating yesterday’s change in heating along the reach gave 0.164. A week of fitted daily heating gave 0.183, and estimated clear-sky sunlight over the moving parcel’s path gave 0.174.

The sunlight response was positive in all 1,194 supported fits. The median was 0.00077 °C per W/m² of mean path radiation. At 4.5 hours it improved daytime RMS error from 0.185 to 0.176 but worsened nighttime error from 0.141 to 0.172. It also lost in the first chronological group. Keep the earlier method for research. Neither new estimate resolves cloud cover, changing transit time or heat exchange at night.

## Reproduction

Use the revision and local changes in the attached plans. Run `python -B verify.py` in this directory with the project Python modules, NumPy and native binding available. It recomputes the six reports with the archived data. See `recovered.json` for individual first-day errors, `duration.json` for the full daily results, `double_day.json` for the alternate frequency and `feather.json` and `path_sun.json` for the Gridley comparisons. Each JSON receipt names its source hashes. The empty original archive results are in `sweep.json`.

For full extraction in a separate scratch directory, run `history.py` with the frozen-20261204 gauge database, then `recover.py` with the nov19-frozen database. Keep both sets of files. The two manifests were `ba6a3d45769870e54bde48b8a6b4accc971be631803d1089169caeee9924f874` and `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d`. Each passed all 53 file checks before and after extraction. The two runs took 2 and 3 seconds, peaking at 20,451,328 and 23,752,704 bytes. The independent Linux check and 28 regression tests took 11 seconds and peaked at 81,272,832 bytes. No protected tests, issued forecasts or operating settings were changed.
