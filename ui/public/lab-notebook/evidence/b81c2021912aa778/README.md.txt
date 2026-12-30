# An upstream plateau can outlast a short inflow pulse

The step detector compares the six most recent hours at each incoming gauge with the preceding 24. It asks whether the level has changed beyond ordinary recent spread and then steadied. A sustained step persists at the inlet. Other disturbances return to the current arriving contribution over one mean transit. No observed target enters the decision after cutoff. The alternative role rule reads the release flag, including upstream gauges that are only a model boundary. The ramp rule uses directed change divided by measured variation. All four controls survived the common support and mass checks.

| Rule | Four deficits, first day | Four deficits, full | Other nine, first day | Other nine, full |
| --- | ---: | ---: | ---: | ---: |
| Finite transit | 20.45% | −0.004% | 17.07% | 0.52% |
| Release role | 20.94% | 6.58% | 16.69% | 10.54% |
| Stable step | 20.26% | 1.05% | 16.53% | 0.84% |
| Directed ramp | 21.50% | 1.01% | 18.22% | 5.74% |

Positive gains mean lower station-normalized RMSE than holding the downstream reading. Only the step rule cleared the initial group conditions. The release role rule improved just two of four primary reaches over the full interval. The ramp rule increased Colusa error by about 50%. The analysis retained all 105 cases, with maximum relative water closure error under six parts in a quadrillion.

## Why the first screen is insufficient

At Vernalis the stable-step rule reduced first-day error from 4.541 to 1.993 m³/s and full error from 9.904 to 9.466. The first day improved on all seven starts. At Ripon the first day improved by 56.38% on the pooled score and on six starts. At Stevinson the first day worsened by 10.88%. Colusa's 25.13% first-day gain came from one of seven starts, with a median deterioration of 0.754 m³/s. Its full-period RMSE rose by 4.39%.

At the primary sites only one full-period improvement exceeded 1%. The other two nominal gains were less than 1%, including an essentially unchanged Marysville score. The second-week group score deteriorated by 0.03%. A numerical pass here cannot establish that an operational change would help. Date, input-age and gauge stresses are still necessary.

The [case receipt format](../budget216_paths_20261230/README.md) applies. In each method's details, persistent_fraction gives the portion of each incoming difference kept beyond forecast cutoff. The effect section lists median improvements in m³/s and overall changes relative to holding.

## Reproduction

Use the [preceding setup](../budget216_finite_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
M=$V/budget216_duration_20261230
export PYTHONPATH="$PWD/$M:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$M/check_duration.py"
python -B "$M/duration.py" "$REF" "$OUT/duration.json"
cmp "$M/results.json" "$OUT/duration.json"
~~~
