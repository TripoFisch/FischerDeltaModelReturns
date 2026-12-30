# Station calibration can be shared across time

The [rolling forecast comparison](../budget216_days_20261230/README.md) showed how an independent, adverse change to each target can erase nominal gains. A single meter carrying one scale error before and after a forecast creates a different test. At one hour of reporting delay the current held estimate and each [direct feeder contribution](../budget216_feasibility_20261230/README.md) were rebuilt independently. All original and moving scores and the matched targets were verified first.

## Stress results

The table counts the combinations of ±5% multiplicative errors giving a tied or worse squared-error result for fixed travel against holding. Fixed calibration applies the same factor to a receiver's history and its verification data. In the discontinuity scenario these two factors vary separately.

| Station and comparison | Targets | Fixed calibration | Discontinuity | First adverse discontinuity magnitude |
| --- | ---: | ---: | ---: | ---: |
| Freeport original first day | 322 | 0 of 8 | 0 of 16 | Above 20% tested |
| Freeport original 14 days | 8,612 | 0 of 8 | 0 of 16 | Above 20% tested |
| Freeport later first day | 3,811 | 0 of 8 | 3 of 16 | 4.72% |
| Freeport later week | 29,690 | 0 of 8 | 4 of 16 | 3.64% |
| Vernalis original first day | 672 | 0 of 16 | 0 of 32 | 5.24% |
| Vernalis original 14 days | 9,375 | 0 of 16 | 0 of 32 | 6.96% |
| Vernalis later first day | 8,703 | 0 of 16 | 0 of 32 | 6.47% |
| Vernalis later week | 32,800 | 0 of 16 | 0 of 32 | 13.06% |

At the most adverse tested Freeport rolling-day combination, receiver history was scaled by 0.95 and receiver verification by 1.05. The two feeder gains were 1.05. The held-flow RMSE was 39.84 and fixed travel 40.05 m³/s at that corner. This is a stress calculation with a discontinuity at each forecast issue. It does not show that any actual sensor shifted.

## Reproducible bounds

The paired squared-error advantage is the negative sum of the squared feeder changes and their cross-term with the held error. For a single receiver scale it is linear, and in each feeder scale it is concave. Its minimum on the indicated box occurs at an endpoint in each dimension. The saved scatter matrices allow a reader to reproduce the bounds without the individual station time series. The same per-key multiplier was used at all origins in each grouped comparison. The number of adverse corners is not a probability. These scenarios do not cover time offsets, nonlinear drift, a blocked instrument or measurement location. The five-percent tests are hypothetical and do not establish the accuracy of a particular gauge. No prior gate is relaxed.

## Reproduction

Use the [preceding setup](../budget216_cold_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BJ=$V/budget216_calibration_20261230
export PYTHONPATH="$PWD/$BJ:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BJ/check_calibration.py"
python -B "$BJ/calibration_box.py" "$REF" "$OUT/calibration.json"
cmp "$BJ/results.json" "$OUT/calibration.json"
~~~
