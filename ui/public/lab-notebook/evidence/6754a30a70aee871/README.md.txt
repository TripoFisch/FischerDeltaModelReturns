# Can half a year of temperatures guide a fortnight?

Two studies registered December 28, 2026 UTC. Each start at 08 UTC from July 1 through November 19 uses the last week of measurements for the local daily and tidal signals. The new estimates add a change in the background temperature using other interior thermometers. Each donor contributes its preceding 180 days. Remove the target and take the median change among at least three supported donors. The first estimate fits a single annual sine and cosine with constant. The second estimates a nonnegative response to clear-sky heating using the river model's existing solar calculation. It chooses between immediate response and five delayed responses by prior residual error alone.

## Error of daily means in °C, lower is better

| Sites | Days | Last | 25 h mean | Weekly cycles | Annual fit | Delayed sun |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Inflows | 10,711 | 1.403 | 1.359 | 1.417 | 1.244 | 1.227 |
| Interior | 11,002 | 1.087 | 1.121 | 1.106 | 0.926 | 0.909 |
| Marsh | 952 | 1.440 | 1.556 | 1.669 | 1.240 | 1.193 |
| Inflows, day 14 | 752 | 1.921 | 1.893 | 1.953 | 1.600 | 1.557 |
| Interior, day 14 | 779 | 1.548 | 1.584 | 1.576 | 1.218 | 1.171 |
| Marsh, day 14 | 68 | 2.123 | 2.208 | 2.370 | 1.626 | 1.541 |

Each number is RMS over the same eligible station and lead days. The starts overlap. Restricting to every fourteenth issue lowered RMS relative to holding from 2.319 to 2.231 at inflows, 1.110 to 0.861 inside the Delta and 1.399 to 1.205 at the marsh with delayed sun. The simple 25-hour mean did better at inflows on that subset, with 1.676 °C RMS. A [known July disagreement](../bay_freeport_heat_20261227/README.md) affects Freeport.

Week-two RMS for delayed sun was 1.448, 1.103 and 1.448 °C, compared with 1.701, 1.360 and 1.831 for holding. However, the July interior estimate rose to 0.809 from 0.688 for holding and 0.647 for cycles alone. September interior RMS was 0.880 versus 0.779 for holding. The annual fit also missed July and September. The preferred time scales varied. Among 818 eligible donor and issue combinations, 331 favored 56 days and 257 favored 28. They describe the fitted seasonal response. Water residence time was not measured.

Neither proposal meets the monthly limits. Both Mallard sites had only 34 eligible autumn issues. The rest had 98 to 142 each. No start qualified under the stored historical receipt clock. No matching sequence of DSM2 and Sturgeon temperature forecasts is available. Keep these estimates for further testing and leave forecast settings unchanged.

## Reproduction

Use base Sturgeon 2.1.2 `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier local thermometer and solar studies. From the model directory run `PYTHONPATH=python python -B tools/validation/bay_seasonal_heat_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_seasonal_heat_20261228/test_sunshine.py`. The full results include the coverage, fitted responses, station, month and lead scores. Both machines verified the scores and passed 97 tests. The guest check took nine seconds, peak memory 107,200,512 bytes.
