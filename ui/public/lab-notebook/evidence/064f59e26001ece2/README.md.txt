# A warning that accounts for expected movement

The previous relative-movement warning [missed three imposed zeros](../budget216_misses_20261230/README.md) at Freeport. A natural tide reversal did not account for them. This experiment tested whether earlier motion could estimate a plausible current change before the observed number was presented to a detector.

At a gauge with [coherent prior tidal motion](../budget216_coherence_20261230/README.md), compare the current reading with the last one plus a historical change across the same gap. Otherwise, compare it both with the previous available reading and with a guarded continuation of the last movement. The joint rule requires both ordinary comparisons to flag. The station identifier is unused.

## Scheduled challenge

| Change at least 5 m³/s | Count at 15-minute reporting delay | Earlier relative detection | Joint warning |
| --- | ---: | ---: | ---: |
| Tenfold | 790 | 790 | 790 |
| Imposed zero | 601 | 598 | 601 |
| Half the value | 423 | 414 | 421 |
| 25% high | 355 | 332 | 348 |

The number of ordinary alerts fell from 58 to 38 under that clock. The joint warning retained the four earlier motion alerts, including the Vernalis rise and return, and the Gridley and Tuolumne changes. Seventeen of its ordinary alerts occurred within two hours of a preceding alert at the same site. These are review events. They do not establish that a sensor is faulty.

## Transfer limits

The tidal change alone left two alerts at 11374000 on surviving write times, just above the 1% limit. The trend-only ordinary comparison raised the uniform-clock total to 59. The joint rule dropped the total to 38 on the uniform clock and zero on the surviving clock. It passed the scheduled trial, retaining broad detection in the simulated challenges. The actual extreme Vernalis update on the surviving clock still lacks enough prior information for a numerical alarm. An independent missing-history warning remains essential.

This is a stress test with one altered input at a time. No historical measurement entered a later comparison in altered form. Previous alarm evidence was verified across the entire panel. The four scheduled trial times per panel were already studied, so the result needs new perturbation times and should never be used to discard observed flows.

## Reproduction

Use the [preceding setup](../budget216_latency_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BI=$V/budget216_innovation_20261230
export PYTHONPATH="$PWD/$BI:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BI/check_innovation.py"
python -B "$BI/innovation_results.py" "$REF" "$OUT/innovation.json"
cmp "$BI/results.json" "$OUT/innovation.json"
~~~
