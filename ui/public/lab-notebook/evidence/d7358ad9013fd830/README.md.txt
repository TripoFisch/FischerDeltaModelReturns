# A faster wave can rescue one crest and miss the rise

The [largest positive and negative changes](../budget216_pulse_20261230/README.md) came on adjacent dates. A distance clock lets an earlier upstream parcel arrive sooner or later while counting each parcel exactly once. Cumulative upstream volume less delivered volume is the remaining travel inventory. Unit speed reproduced the entire earlier fixed control. No signal identifies a station by name.

For a wide channel of fixed width with discharge proportional to depth to the five-thirds power, speed scales as discharge to the two-fifths power. A disturbance in that idealized case travels at five thirds of the mean velocity. The experiment tested each approximation separately and together. These are mathematical sensitivities, with no measurement of actual local wave speed.

## Competing results at Freeport

RMSE is m³/s over the same complete centered discharge targets at one-hour reporting delay. The two selected dates use the first-day targets.

| Comparison | Fixed | Faster disturbance | Flow-dependent speed | Combined |
| --- | ---: | ---: | ---: | ---: |
| November 20 | 21.86 | 35.40 | 43.08 | 52.24 |
| November 21 | 74.81 | 46.26 | 36.84 | 19.03 |
| Original first days | 29.72 | 32.40 | 34.45 | 36.32 |
| Original full periods | 63.42 | 64.20 | 64.29 | 64.85 |
| Later first days | 15.23 | 15.30 | 16.18 | 17.29 |
| Later weeks | 62.35 | 61.99 | 62.08 | 62.44 |

The joint clock improved the diagnosed November 21 miss considerably but still did worse than holding at 13.40. It worsened the preceding issue by 30.39 m³/s. At Vernalis it increased original first-day RMSE from 2.53 to 5.48, also worse than holding at 4.45. Every unconditional speed change breached a wider safeguard.

## Accounting and limits

All four clocks had complete computational support on 196 site and date combinations. The maximum relative continuity residual was below 3.3 × 10⁻¹⁴. The same observation gaps and operating-average definitions remain in the scoring comparison. Conservation alone does not imply correct timing. A crest-dependent branch test is reasonable only if both the rise and the broader results are retained.

## Reproduction

Use the [preceding setup](../budget216_pulse_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BZ=$V/budget216_celerity_20261230
export PYTHONPATH="$PWD/$BZ:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BZ/check_celerity.py"
python -B "$BZ/clock_trials.py" "$REF" "$OUT/celerity.json"
cmp "$BZ/results.json" "$OUT/celerity.json"
~~~
