# The same point can appear alone when receipt history is overwritten

The exceptional measurement is dated November 25, 2026 at 20:45 UTC. Its surviving write time is 21:04:19 UTC. The previous valid 19:45 measurement and next 21:00 measurement both carry November 26 at 06:44:03 UTC in the surviving copies. The [store](../../../python/fdmr_store/__init__.py) replaces the value, qualifier and write time when a later version arrives. A surviving timestamp does not tell us whether the same row was visible earlier.

Under a literal replay of these surviving writes, only one Vernalis reading is available at 21:04:19. The next batch exposes 1,315 readings in the permitted history, including 93 readings measured within the day before the unusual point. A hypothetical no-agency fallback could therefore hold the unusual point for 34,784 seconds, or 9 hours 39 minutes 44 seconds in this reconstruction. That spans 38 aligned quarter-hour marks and nine whole hours. No earlier observation could be used as a substitute at the first surviving cutoff.

## Conditional error and information delay

The existing no-forecast [Delta hold](../../../python/fdmr_runner/delta.py) was evaluated solely against in-memory rows visible at each hypothetical cutoff. Its first-cutoff error was 535.05 m³/s over the next hour and 535.18 over the next 24 hours. At the next surviving batch the corresponding errors were 0.00 and 0.55. Support differed across those two cutoffs. These values do not demonstrate actual exposure, lost service or a deployed forecast. A moving-cutoff control caught an early implementation that verified the held segment from the original start instead of the chosen receipt. The corrected verification starts at the moving cutoff.

With an illustrative uniform delay of 0, 15, 30, 60 or 120 minutes the exceptional point remains the latest reading for exactly one 15-minute interval. Only the 15-minute delay overlaps an aligned whole hour, counting a value at its exact availability boundary. The previous valid reading is available with each uniform delay. In that scenario its use would give next-day error between 0.298 and 0.330 m³/s rather than the extraordinary hold error. At the actual first surviving timestamp that alternative has no support.

The original full-panel reference score remains unchanged and includes every measured quarter. An audit of a model's actual emitted forecast would require the immutable issue inputs, original provider issue and service time. Those records are outside this experiment.

## Reproduction

Use the [preceding setup](../budget216_excursion_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
RF=$V/budget216_receipt_20261230
export PYTHONPATH="$PWD/$RF:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$RF/check_receipt.py"
python -B "$RF/inlet_receipt.py" "$OP" "$REF" "$OUT/receipt.json"
cmp "$RF/results.json" "$OUT/receipt.json"
~~~
