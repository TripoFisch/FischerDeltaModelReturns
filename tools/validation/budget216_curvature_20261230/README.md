# A successful crest fit at one site did not transfer

The [unconditional faster clock](../budget216_celerity_20261230/README.md) helped during the biggest Freeport overshoot but damaged the rise. This test looked only at each feeder's last four measured six-hour means. A quadratic fit with sufficient support and a slowing rise could change the travel clock on that branch. The weight of each path was fixed over the entire trajectory and no later information entered the crest estimate.

## The two selected issues

| First-day Freeport error, m³/s | Fixed route | Faster during crest | Faster and flow-dependent during crest | Blended |
| --- | ---: | ---: | ---: | ---: |
| November 20 | 21.86 | 21.86 | 21.86 | 21.86 |
| November 21 | 74.81 | 46.70 | 19.59 | 19.59 |

On November 21 the fit at Verona placed the crest 1.23 hours before the observed cutoff. The rule changed only that branch. November 20 remained on fixed travel. The prior held estimate, 13.40 m³/s on November 21, still outperformed the adjusted one. Across later first-day Freeport cases the joint version improved 15.23 to 13.01 and the weekly result improved 62.35 to 59.48. Only one Freeport issue triggered. Removing the November 19 panel removed all Freeport benefit.

## Another basin gave a different result

The rule triggered at eleven Vernalis origins. With the November 19 panel omitted, first-day error increased from 2.20 to 2.60 m³/s for the joint change, 2.45 for the faster-only change and 2.41 with blending. Only one date outside the November 19 group improved in the daily comparison. Even when triggered at a tributary, a crest is not sufficient evidence for faster delivery. The largest reported closure residual remained under 3.3 × 10⁻¹⁴. No clock was promoted.

The saved branch weights and fitted times use hours from the feeder cutoff. A null fit denotes a missing or inactive criterion. The [pulse diagnosis](../budget216_pulse_20261230/README.md) informed the trial. Its two chosen dates cannot provide an independent test.

## Reproduction

Use the [preceding setup](../budget216_celerity_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BQ=$V/budget216_curvature_20261230
export PYTHONPATH="$PWD/$BQ:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BQ/check_curvature.py"
python -B "$BQ/crest_trials.py" "$REF" "$OUT/curvature.json"
cmp "$BQ/results.json" "$OUT/curvature.json"
~~~
