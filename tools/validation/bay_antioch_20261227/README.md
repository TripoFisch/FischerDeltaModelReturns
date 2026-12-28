# Conductivity on the two approaches to the western Delta

27 December 2026. Each question has its own plan and notebook entry. Local evidence only, using Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the source receipts below.

Antioch is often too salty by the end of a two-week replay. The storm case reverses the error. Jersey Point does better than holding in all four replays, but misses much of the tidal signal. At Emmaton, locating the sensor on the archived centerline improves estimated daily averages in all four periods. An exact check of what that sensor and output represent is needed before changing anything.

## What the observations say

Daily mean absolute error in µS/cm. Each entry gives the error after one update at the start, followed by the error from keeping the last reading. Each supported day counts once. A day needs at least 48 paired quarter hours. All first three events have 14 days. The storm column includes the supported day count.

| Gauge | September 3 | October 3 | November 2 | November 19 | Storm days |
| --- | --- | --- | --- | --- | --- |
| Antioch ANH | 892 / 526 | 671 / 433 | 645 / 1977 | 977 / 521 | 10 |
| Jersey Point JER | 92 / 145 | 71 / 187 | 88 / 297 | 228 / 432 | 14 |
| Emmaton EMM | 425 / 95 | 542 / 283 | 608 / 1639 | 466 / 477 | 13 |
| Collinsville CSE | 548 / 468 | 797 / 1062 | 563 / 1896 | 1143 / 1115 | 14 |
| Port Chicago PCT | 1768 / 1592 | 2843 / 867 | 2107 / 1067 | 1192 / 1845 | 7 |

Errors by direction change sign between the rivers and Port Chicago. The calculations separate intervals of mixed flow. Direction comes from the model. A tidal phase error, a shift in the front and exchange with slow water can all create differences between directions. The single-volume explanation fails its Emmaton test.

## What DSM2 can tell us

The only matched DSM2 check here is a different December development replay. In all four groups Sturgeon beat DSM2 at both Antioch and Emmaton. Holding lost at Antioch and won at Emmaton. The two models share more than 99% of their mean squared error in the sense that their average error accounts for that share. That finding does not identify the cause. At most these comparisons span 6 to under 120 hours. Some times recur in several forecasts. No two-week competition can be inferred.

## Reproduction

Run `python -B verify.py` here with Python 3.11 or later, NumPy, the sibling validation studies and original region files available. This checks the compressed observations and controls, verifies two synthetic limits and recomputes the five summary files, including the earlier clock-alignment inputs. Use `transect_scores.json` for the daily and instantaneous error split and the range at the channel probes, `directions.json` for station clocks and water direction, `placement.json` for coordinates and diagnostic interpolation, `exchange.json` for the harmonic test and `december.json` for matched comparisons. Keep the source and line endings as archived for hash checks.

For independent extraction use an empty working folder and this checkout on the local research guest. Follow the compute instructions for the isolated environment and native build. Verify all 53 file hashes in each frozen package against its materialization receipt before and after. Run `python /path/to/transect.py /path/to/frozen-20261204 sep03`, repeat for `oct03` and `nov02` and use `nov19-frozen nov19` for the fourth case. The original cases start at 08 UTC for 336 hours. The storm starts at 12 UTC for 332 hours. The last storm day has 20 possible hours. Some historical river inputs use later knowledge and archived readings may have been revised. The held comparator requires a reading within six hours before or at issue. None of the five verification sites supplies the update. These are replay controls from the seasons and marsh experiments and use their startup rules. They do not measure current issued forecasts.

The passive probe run checks the original 553-channel water, predictions and both mass ledgers without changing transport. Unaccounted fractions were below one part per million. Four workers completed in 329 seconds with a combined peak of 4,200,296,448 bytes. For each case the JSON receipt identifies the source files and NPZ. The NPZ site columns give reading, free simulation, initialized simulation and five initialized samples at quarter-channel intervals including both endpoints. Water samples have their own five-minute clock. The raw gauge rows retain timestamps. Use `python placement.py /path/to/amber24/extract.zip` in a separate copy to reconstruct the map subset from the archived geometry. See the previous Port Chicago study for the archive receipt and the thirty-first scorecard experiment for the December inputs.

- First three package manifest `ba6a3d45769870e54bde48b8a6b4accc971be631803d1089169caeee9924f874`
- Storm package manifest `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d`
- Native library `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`

No operational changes. The four trials are development evidence. No protected period was opened.
