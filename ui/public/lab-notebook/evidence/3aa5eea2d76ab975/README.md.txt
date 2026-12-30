# Let the preceding motion choose the clock

An unrestricted phase projection was harmful on most rivers. This trial chose between two unchanged predictions using the earlier hydrograph at each receipt. The decision function does not take a gauge identifier. It requires repeating three-hour movements, substantial oscillation in both directions and a better match on a tidal day than on a 24-hour clock. At least six earlier three-hour tracks must have readings. Unknowns revert to holding the latest measurement.

## What improved at Freeport

The table shows rolling flow RMSE in m³/s after each update. The input archive and future measurements are identical to the [unrestricted trial](../budget216_rolling_20261230/README.md). All raw absolute and squared errors were checked for each station and reporting scenario.

| Advance clock | Horizon | Decisions | Fresh hold | Clock comparison | Improved | Worsened |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Uniform 15 min | 1 hour | 9,365 | 37.43 | 20.29 | 6,915 | 1,777 |
| Uniform 15 min | 6 hours | 9,229 | 110.55 | 52.03 | 7,740 | 816 |
| Uniform 15 min | 12 hours | 9,061 | 117.20 | 59.45 | 7,891 | 497 |
| Surviving writes | 1 hour | 319 | 98.67 | 46.52 | 269 | 50 |
| Surviving writes | 6 hours | 310 | 157.75 | 67.52 | 281 | 29 |
| Surviving writes | 12 hours | 298 | 152.75 | 75.67 | 267 | 31 |

Ties remain in the denominator. The 15-minute clock improved Freeport RMSE over all seven open starts at every duration. Surviving-write comparisons were possible at Freeport only from the November 19 start. The two sets share observations and count overlapping targets.

## What did not transfer

Resemblance alone breached tolerances on three station and clock pairs at one hour, ten at six hours and eleven at twelve. Requiring energetic oscillation still failed on the Tuolumne below La Grange at six and twelve hours. The additional ordinary-day comparison passed the predeclared tolerance. It switched on only five gauge keys with uniform delay and at Freeport alone on surviving timestamps.

At Modesto all eight changed one-hour forecasts worsened. The site's twelve-hour RMSE rose from 1.172 to 1.190 m³/s. The two switched forecasts below La Grange also worsened. The Stanislaus release at OBB was mixed, with twelve-hour station error improving from 2.307 to 2.298. Only three decisions changed at 11376550. This is insufficient to establish broad portability.

A stronger independent oscillation test and a check of forecast latency are still needed. Point discharge differs from the 25-hour mean used by the Delta fallback. This result changes no operational boundary or measured score.

## Reproduction

Use the [preceding setup](../budget216_injection_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AX=$V/budget216_coherence_20261230
export PYTHONPATH="$PWD/$AX:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AX/check_coherence.py"
python -B "$AX/gated_comparison.py" "$REF" "$OUT/coherence.json"
cmp "$AX/results.json" "$OUT/coherence.json"
~~~
