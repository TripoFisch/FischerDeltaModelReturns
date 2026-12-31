# Restore the short delay only at the endpoint

The method based on earlier six-hour changes improved both total and
mean-removed Martinez error on all 11 affected starts. It also improved
all four affected Delaware City starts. The next test is how the
correction travels through the Delta. **No live model was changed.**

| Gauge | Supported starts | Changed | RMS cm, current → changes method | Mean absolute M2 timing error, minutes |
|---|---:|---:|---:|---:|
| Martinez | 12 | 11 | 8.391 → 8.114 | 5.525 → 2.396 |
| Delaware City | 11 | 4 | 20.703 → 20.415 | 7.710 → 6.282 |
| South Padre | 12 | 1 | 8.617 → 8.615 | 6.969 → 6.422 |
| Long Beach | 0 | 0 | No comparison | No comparison |

There were 15,789 eligible water levels at Martinez, 7,367 at Delaware
City and 7,964 at South Padre. The single change at South Padre was too
few to demonstrate transfer. The ordinary signed-level method also
passed at Martinez and Delaware City, with 8.125 and 20.399 cm RMS
respectively. The stable method reduced Martinez error but changed only
two Delaware City starts and could not establish transfer.

These are historical 2022 forecasts fitted using earlier observations
downloaded after the period. The local astronomic controls are separate
from the deliberately displaced experiments. The test does not imply
that moving an astronomical reference is better than the local forecast.

## How the pairs were selected

[NOAA station metadata](https://api.tidesandcurrents.noaa.gov/mdapi/prod/)
listed 243 active measured stations in the continental study box and
1,260 reference prediction stations across the returned catalogue.
We ranked the active pairs with continuous astronomical predictions by
straight-line separation and chose the nearest pair on each coast.
These distances help locate comparisons. They do not define travel paths.

| Gauge | Source of astronomical tide | Separation | Setting |
|---|---|---:|---|
| CDEC Martinez | NOAA 9415102 Amorco Pier | about 1.55 km | [Bay entrance timing pair](../delta_tide_clock_20261231/README.md) |
| NOAA 8779748 South Padre Island Coast Guard | 8779749 SPI Brazos Santiago | 1.41 km | [Brazos Santiago Pass](https://www.nauticalcharts.noaa.gov/publications/coast-pilot/files/cp5/CPB5_C11_WEB.pdf#page=20) |
| NOAA 8551762 Delaware City | 8551910 Reedy Point | 3.03 km | [Delaware River](https://tidesandcurrents.noaa.gov/benchmarks/8551762.html) and [C&D Canal](https://tidesandcurrents.noaa.gov/benchmarks/8551910.html) |
| NOAA 9410678 Long Beach Fire Boat Pier | 9410660 Los Angeles | 6.05 km | [Connected harbors](https://nauticalcharts.noaa.gov/publications/coast-pilot/files/cp7/CPB7_C04_WEB.pdf) |

Long Beach had astronomical predictions but no valid earlier cutoff
at any registered 2022 start. NOAA lists [the current installation](https://tidesandcurrents.noaa.gov/stationhome.html?id=9410678)
in March 2026. Keep this pair unsupported for the fixed calendar.

## Three endpoint repairs

Each method changes only a zero-lag estimate between different
stations and only if the new estimate has magnitude below half a
15-minute interval. The level method uses a two-sided peak estimated
from the same earlier levels. The changes method compares six-hour
differences to reduce sensitivity to slower disturbances. The stable
method also requires the full week and both halves to support the same
direction at short lag. All other cases keep the original array.

A synthetic five-minute delay in either direction returned zero in the
old fit. All three alternatives recovered those delays within 0.007
minutes. That result checks the algorithm. It does not measure the
accuracy of a physical instrument. Known 12- and 44-minute delays and
same-station controls kept the original predictions.

The fixed holdout covers 14 days after noon UTC on the first of each
month of 2022. Keep all unchanged cases in the site statistics. Only
a supported change can count as a win. Compare total and centered RMS,
first-day error, and mean absolute M2 amplitude and timing error using
the same masks as the preceding clock experiment. Differences between
observations at the two gauges use coincident half hours only and never
enter the forecasts.

## Reproduction

Use the same [clock study](../delta_tide_clock_20261231/README.md)
environment with a new private WORK directory. MONTHS is the twelve
calendar months of 2022 in order.

1. Run `python clock_pairs.py WORK`. Compare the public metadata hashes
   to [the original issue receipt](edge-lock.json). Current metadata can
   change. Keep the geographical pair list fixed for the original run.
2. Run `python clock_edge_files.py WORK MONTHS`. Then run
   `python clock_edge_seal.py WORK --check` and
   `python clock_edge_seal.py WORK`. Keep the issue digest.
3. After that lock, run `python clock_edge_files.py WORK MONTHS --later`
   and `python clock_edge_score.py WORK`. Verify [paired rows](edge.csv)
   and [eligibility and transfer](edge-screen.json). Fresh receipts
   require a separate archive.
