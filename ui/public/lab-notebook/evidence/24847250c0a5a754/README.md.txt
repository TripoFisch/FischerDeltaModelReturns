# The large reading came just after a gap

At USGS 11303500 a provisional point at November 25, 2026, 20:45 UTC differed by 535.188 m³/s from both of its bounding observations. The previous valid point occurred at 19:45 UTC and the next at 21:00 UTC. The two bounding values agreed exactly. Three intervening quarter-hour slots before the departure had no measured values. An immediate-neighbor check could not examine it. An alarm based on the preceding available value alone could call for review, although the subsequent return was unknown until later.

Across the 28 gauges with observations there were 254,831 measured quarters on this grid and 254,433 supported interior checks with the two-hour limit. The large-return test flagged one point, Vernalis. The preceding-only rule produced 15 alarms including 14 at Freeport, where flow strongly oscillates through low values. A milder return screen yielded six alerts across four gauges. When allowing 6 or 24 hours for each neighbor the major count was still one. The test also flags a real, synthetic single-quarter hydropeak, so crossing a threshold cannot justify treating a value as invalid.

## Upstream consistency

The three monitored inputs were USGS Crows Landing, Modesto and Ripon. A maximum minus minimum was computed over the 97 measured quarters in a 24-hour span around each input's expected arrival contribution. All three had complete coverage at the tested shifts. Adding their full ranges together allows each to peak at a different instant. It is deliberately generous.

| Assumed shift | Sum of measured ranges, m³/s | With opposing 5% stress, m³/s |
| --- | ---: | ---: |
| None | 0.680 | 2.968 |
| Travel at 0.5 m/s | 0.566 | 2.888 |
| Travel at 1 m/s | 0.566 | 2.883 |
| Travel at 2 m/s | 0.538 | 2.844 |

The Vernalis departure still exceeded 504 m³/s when its reference and peak moved in opposite directions under the 5% stress. Even the largest combined feeder change leaves a difference greater than 501 m³/s. A sustained 900 seconds at that departure rate would amount to 0.482 million m³. A single point cannot establish such a duration.

## Decision

Request review of this provisional point in any future quality assessment. Treating it as a faulty instrument would require independent evidence. It remains in the reported 11.330 m³/s hold RMSE and accounts for 23.70% of total squared error. No score, stored observation or forecast was changed. The ingestion stamp in the snapshot lies about 19 minutes after the exceptional measurement. We do not infer actual issue-time eligibility from a single stamp. In results.json the numerical feed label None denotes simultaneous measurements and the labels 0.5, 1.0 and 2.0 denote travel speed in m/s.

## Reproduction

Use the [preceding setup](../budget216_clock_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
ZE=$V/budget216_excursion_20261230
export PYTHONPATH="$PWD/$ZE:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$ZE/check_excursions.py"
python -B "$ZE/excursion_check.py" "$REF" "$OUT/excursion.json"
cmp "$ZE/results.json" "$OUT/excursion.json"
~~~
