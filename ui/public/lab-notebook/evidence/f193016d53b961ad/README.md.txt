# Signal screening trades one outlet gain for another

The earlier stable-step forecast and all three alternatives used identical inlet continuations and in-flight storage. After limiting the predicted outlet change, the budget exposes exactly how much extra signed lateral flow or temporary storage that would require.

| Rule | Four deficits, first day | Four deficits, full | Other nine, first day | Other nine, full |
| --- | ---: | ---: | ---: | ---: |
| Stable step | 20.26% | 1.05% | 16.53% | 0.84% |
| Allow 5% at each end of an observed change | 2.84% | 0.70% | 1.54% | 0.43% |
| All transit paths agree | 5.02% | 0.46% | 2.22% | 0.47% |
| Allow the recent unexplained variation | 18.97% | 0.86% | 14.35% | 0.70% |

All gains use normalized RMSE relative to holding the receiving gauge. The observed local variation changed Stevinson first-day performance from 10.88% worse to 22.00% better. It improved only three of seven starts. Requiring agreement helped the pooled Stevinson result by 34.26% but improved just two starts. At Ripon the meter band removed essentially all the first-day advantage. The local method retained 32.75% at Ripon and 48.79% at Vernalis.

A conditional mass balance exposes a further limitation. At Colusa the local method required 7.33 million m³ of absolute additional exchange across seven cases, compared with 27.29 million for the meter band. The comparison refers to the accumulated absolute differences, including return in the opposite direction. It does not specify a required reservoir capacity. None of these exchanges is measured directly.

## Evidence

Only one of the twelve clock and meter cases passed the original screen for the local method and none passed for the other two alternatives. No alternative passed any of the seven date-deletion panels. Nominal case errors and volumes follow the [existing convention](../budget216_paths_20261230/README.md). The stress and omitted groups retain adverse sites, coverage and group gains at each horizon. The other controls retain the original cutoff fallback at missing hours. All nominal baseline errors agree with the prior evidence within its published rounding.

## Reproduction

Use the [preceding setup](../budget216_stress_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
T=$V/budget216_signal_20261230
export PYTHONPATH="$PWD/$T:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$T/check_signal.py"
python -B "$T/signal_check.py" "$REF" "$OUT/signal.json"
cmp "$T/results.json" "$OUT/signal.json"
~~~
