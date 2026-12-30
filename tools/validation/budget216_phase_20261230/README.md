# Timing a tide that never crosses zero

The [previous comparison](../budget216_context_20261230/README.md) found that a three-hour warning at Freeport commonly lacked an upstream counterpart. An earlier swing of similar magnitude and direction at the same phase gives another explanation. This experiment used only measurements available by the alert. The forecast sensitivity used the earlier cycle's subsequent change, which was also in the past by the alert cutoff.

| Clock | Episodes recognized with 24 hours | 12 h 25 min | 24 h 50 min |
| --- | ---: | ---: | ---: |
| Surviving write times | 1 of 11 | 2 of 11 | 9 of 11 |
| Uniform 15-minute delay | 23 of 54 | 20 of 54 | 41 of 54 |

The previous single 24-hour cycle looked similar on 51 of the 54 cases, but only 23 retained a majority after considering as many as four earlier cycles. The tidal-day clock held up better. None of the three repeated-cycle tests explained either Gridley or Vernalis under uniform delay.

## What happened over the following measured hour

| Freeport reporting scenario | Measured targets | Fresh hold RMSE | Tidal-day RMSE | Fresh hold MAE | Tidal-day MAE | Episodes improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Surviving write times | 44 | 39.72 | 20.91 | 35.45 | 13.70 | 8 of 11 |
| Uniform 15-minute delay | 216 | 37.41 | 22.98 | 32.69 | 16.25 | 38 of 54 |

Errors are m³/s. The alternative retained the fresh observation when prior cycles failed to agree. All original targets and unadjusted errors are in the evidence. On the surviving clock the ordinary day increased RMSE to 49.76 and the half tidal day increased it to 41.39. Mixed episodes and gaps remain important.

The comparison used a preselected set of strong swings at an already identified tidal site. The two clocks overlap. No benefit has been established yet at ordinary times, over a longer horizon or against an official forecast. Freeport's high-frequency station signal differs from the [filtered inflow](../budget216_inlets_20261230/README.md) used in the Delta fallback. Changing that boundary would require a different test.

## Reproduction

Use the [preceding setup](../budget216_context_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AP=$V/budget216_phase_20261230
export PYTHONPATH="$PWD/$AP:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AP/check_phase.py"
python -B "$AP/phase_at_issue.py" "$REF" "$OUT/phase.json"
cmp "$AP/results.json" "$OUT/phase.json"
~~~
