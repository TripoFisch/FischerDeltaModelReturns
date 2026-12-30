# When does spreading the pulse across paths help?

A sharp change can arrive in a deep channel before a shallow margin. The trial spreads the same water over three idealized paths. It keeps the inlet observations and initial downstream anchor fixed. The inverse fits a convex mixture to recent six-hour changes before each forecast cutoff. The fit has no knowledge of later targets. This idealization does not use a measured map of the paths.

| Rule | Four deficits, first day | Four deficits, two weeks | Other nine, first day | Other nine, two weeks |
| --- | ---: | ---: | ---: | ---: |
| Single path with anchor | 10.20% | −1.23% | −11.39% | 17.12% |
| Fixed fast, central and slow paths | 22.19% | −1.38% | 4.89% | 12.97% |
| Central path plus slow arm | 12.79% | −0.04% | 6.06% | 12.41% |
| Recent changes estimate the mixture | 21.03% | −1.62% | 19.56% | 10.33% |

Positive percentages mean lower station-normalized root mean square error than holding the latest receiving gauge. At Vernalis, the slow arm reduced first-day RMSE from 4.54 to 1.56 m³/s and improved all seven starts. Its 14-day RMSE rose from 9.90 to 9.99. The recent-change method lowered Ripon first-day error from 1.508 to 0.567 m³/s with six improved starts. At Colusa the first-day change was 35.69 to 26.63, but only one start improved. Its two-week error rose from 25.54 to 45.35. Large events can dominate pooled scores.

Of 105 possible cases, 104 supported every method. Freeport on November 19 lacked enough paired history at the slowest speed. The inverse had enough historical signal in 101 cases. Three used the fixed mixture. Numerical volume closure was better than 1.4 × 10⁻¹⁵ relative. The predeclared support and late error requirements failed. A finite-duration wave forecast warrants a separate test.

## Reproduction

Apply the original trial setup from the [read-only assessment](../budget216_arrival_review_20261230/README.md). Use only the pinned gauge archive and a fresh output location. In results.json rows, rmse follows rmse_order, daily holds the fourteen daily errors and volume follows volume_order. Rates are m³/s, storage terms are million m³ and error is the dimensionless closure residual. Null daily values have no targets. Group and case outputs are rounded to ten significant figures after scoring.

~~~sh
H=$V/budget216_paths_20261230
export PYTHONPATH="$PWD/$H:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$H/check_paths.py"
python -B "$H/split_paths.py" "$REF" "$OUT/paths.json"
cmp "$H/results.json" "$OUT/paths.json"
~~~
