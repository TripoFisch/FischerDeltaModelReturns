# Shift each issue date forward and keep the same measured river

The [fixed route](../budget216_feasibility_20261230/README.md) was frozen. Its original seven starts were checked against the earlier results, then left out. Each of the same open panels offered up to thirteen later daily issues with another nominal day left to score. No record beyond the previous authorized intervals was consulted. The archive is a development panel. Adjacent issues and many weekly targets overlap.

## Measured results at one hour of reporting delay

All RMSE and MAE values use m³/s. Counts are matched observations per issue, with overlaps across rolling windows.

| Gauge | Lead window | Issues | Targets | Held RMSE | Fixed RMSE | Held MAE | Fixed MAE | Issues improved |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vernalis | Day | 91 | 8,703 | 6.37 | 6.10 | 1.62 | 1.30 | 58 |
| Vernalis | Week | 49 | 32,800 | 10.61 | 10.53 | 4.74 | 4.66 | 32 |
| Freeport | Day | 84 | 3,811 | 22.61 | 15.23 | 14.72 | 9.16 | 66 |
| Freeport | Week | 49 | 29,690 | 63.34 | 62.35 | 41.28 | 38.21 | 34 |

Freeport requires each corresponding 100-sample mean window to fit entirely in the future observed archive. A final day with only 96 available quarters provides no such window. That excludes the last daily issue per panel from the Freeport comparison. The weekly comparisons use nominal full weeks and only available measured centers. Hour-zero, six- and 24-hour reporting scenarios and the single-path control remain in the evidence.

## Gates that failed

Freeport day-one error improved in all seven panel groups and weekly error in five. However, the largest single first-day loss was 61.40 m³/s on the issue two days into the November 19 panel. Without that entire panel, first-day RMSE still improved from 13.75 to 8.73. A worst-direction independent target shift of 3.69% can erase the unperturbed pooled day-one advantage, and 2.08% can erase the weekly one. These are break-even stress magnitudes under adverse directions, never field accuracy claims.

Vernalis day-one fixed travel passed its individual screens. Its 0.73% week gain fell short of 1%. Under the single 1 m/s path the Freeport weekly result at 24 hours of delay worsened from 71.97 to 72.13. The fixed route had no computational fallbacks in this panel, with a relative closure residual below 5 × 10⁻¹⁵. Keep all raw scores and test calibration that is shared over time without relaxing the prior decision.

## Reproduction

Use the [preceding setup](../budget216_feasibility_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BD=$V/budget216_days_20261230
export PYTHONPATH="$PWD/$BD:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BD/check_days.py"
python -B "$BD/daily_origins.py" "$REF" "$OUT/days.json"
cmp "$BD/results.json" "$OUT/days.json"
~~~
