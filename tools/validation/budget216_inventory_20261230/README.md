# Changing arrival time without adding water

The [phase-only forecast](../budget216_centering_20261230/README.md) could add tens of millions of cubic metres when held too long. This trial uses the phase information to shift when upstream water arrives. It temporarily borrows from or adds to the modeled water still in transit, with exactly the original initial and final volume. Changed discharge is filtered after this operation. The final and initial 25-hour averaging windows exclude some raw delivery times. The ledger therefore records those edge differences separately.

## One-hour reporting delay

On the seven original issue dates, every flow estimate here is compared against the same complete future 25-hour windows. RMSE is in m³/s.

| Method | First available day | All days | First-day starts closer than hold |
| --- | ---: | ---: | ---: |
| Held mean | 43.23 | 65.54 | Reference |
| Fixed transit | 29.72 | 63.42 | 7 |
| Half timing shift | 26.13 | 63.38 | 7 |
| Full timing shift | 22.70 | 63.36 | 5 |
| Shift only if both signals agree on direction | 22.40 | 63.36 | 7 |

The agreement check changed four estimates at this delay and 20 across the six delay cases. The largest temporary inventory change in any scenario was 4.14 million m³. Every trial closed to within 0.00001 m³ summed absolute continuity error and less than 0.000001 m³ net raw discharge difference. This arithmetic cannot establish actual physical storage capacity.

## Why we are keeping the control

Excluding November 19 as a stress check, the directional version improved first-day fixed-travel error from 6.04 to 5.55 m³/s at one-hour reporting lag. At three hours it raised error from 6.38 to 11.86. At six hours the reversal was 7.85 to 10.24. None of the alternatives passed every control against fixed arrival.

Reproducing the prior baseline initially exposed an inconsistency at six and twelve hours on November 19. The earlier fixed calculation had followed the unavailable training branch and held flow. That exact fallback is retained here for comparability. The [independent eligibility study](../../../docs/lab-notebook/entries/budget216-feasibility-20261230.json) tests that issue separately. A synthetic negative-flow test was also corrected before scoring because its first perturbation kept the test flow positive. These controls never alter the observed data.

## Reproduction

Use the [preceding setup](../budget216_centering_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BV=$V/budget216_inventory_20261230
export PYTHONPATH="$PWD/$BV:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BV/check_inventory.py"
python -B "$BV/inventory_trials.py" "$REF" "$OUT/inventory.json"
cmp "$BV/results.json" "$OUT/inventory.json"
~~~
