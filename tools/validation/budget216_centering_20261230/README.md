# A better point estimate does not guarantee a better freshwater boundary

The [point-flow experiment](../budget216_coherence_20261230/README.md) projected a tide. Freeport's [Delta fallback](../budget216_inlets_20261230/README.md) instead holds the last 25-hour average. Its effective center is 49 quarters, or 12 hours 15 minutes, behind the last available sample. A projected replacement uses 51 measured quarters plus 49 estimated ones. It never becomes an observed value.

## Actual future centered discharge

One-hour reporting delay, RMSE and MAE in m³/s. Every target is an average of 100 measured quarter-hours strictly after the issue. The first day has 11.5 supported hours per start. The full comparison contains 2,153 hours of complete centers.

| Estimate | First RMSE | First MAE | Full RMSE | Full MAE | Starts closer over full period |
| --- | ---: | ---: | ---: | ---: | ---: |
| Held 25-hour mean | 43.23 | 24.61 | 65.54 | 46.30 | Reference |
| Existing fixed travel test | 29.72 | 15.82 | 63.42 | 44.50 | 6 |
| Projected new mean | 22.23 | 15.61 | 65.62 | 47.78 | 2 |
| Quarter of that update | 37.75 | 22.31 | 64.78 | 46.48 | 3 |
| Fading over 25 hours | 33.26 | 20.37 | 64.73 | 45.85 | 5 |

## Why a favorable short result is insufficient

On November 19 the projected displacement was +59.66 m³/s. Holding it raised implied water delivery over the scored centers by 66.85 million m³. Fading reduced this to 3.11 million m³. The full update lowered first-day error from 111.08 to 51.69 m³/s there, yet increased the full-period error from 94.79 to 103.34.

As a descriptive leverage check, recombining the other six starts from results.json gives first-day RMSE of 11.13 for held flow, 11.44 for the projection, 10.95 with decay and 6.04 for the earlier fixed travel test. The seven-start result remains the primary score. No omission justifies a promotion.

At 24-hour reporting age even the fading update worsened first-day error from 60.42 to 61.63. The gate failed for all three methods. A correction to timing must also justify where the extra delivered water comes from. Unscored centers and gaps are never filled for scoring. Volumes in the table discussion include only supported centers, separate from a full hydraulic inventory. The unfiltered Vernalis calculation was unchanged.

## Reproduction

Use the [preceding setup](../budget216_offclock_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BC=$V/budget216_centering_20261230
export PYTHONPATH="$PWD/$BC:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BC/check_center.py"
python -B "$BC/inlet_mean.py" "$REF" "$OUT/centering.json"
cmp "$BC/results.json" "$OUT/centering.json"
~~~
