# A controlled fault is different from a suspicious reading

The ordinary archive remains unchanged. A simulated fault perturbs only the single value passed to the detector in a separate calculation. Each check shares its entire earlier history with the original update. Every natural alert count was also reproduced independently for the existing screens. Measurements and forecast scores were untouched.

Four timing opportunities per panel gave 856 scheduled checks across 34 keys. On a 15-minute delay 795 offered a new measurement within six hours and four of those were exactly zero. Under the surviving final writes only 56 had an eligible update. The latter clock provided no bypass cases. A missing opportunity is untested.

## Detection on sizable changes with uniform delay

Only changes of at least 5 m³/s are shown below. The archive also reports all smaller disturbances separately. No detection credit is inferred for an unchanged zero.

| Perturbation | Changed | Previous ratio | Prior envelope | Movement | Relative movement |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tenfold | 790 | 790 | 788 | 790 | 790 |
| Zero | 601 | 0 | 0 | 592 | 598 |
| Half | 423 | 0 | 0 | 63 | 414 |
| 25% high | 355 | 0 | 0 | 0 | 332 |

The two conservative level screens were effectively blind to an imposed zero. The relative rule signaled 598 of 601 zeros above the reporting threshold but caught just 25 of 28 at Freeport, below 90%. Under surviving stamps it raised two ordinary warnings on 199 eligible decisions at USGS 11374000, slightly above the 1% burden gate. The original movement rule caught only 24 of 28 at Freeport.

The relative rule raised 58 ordinary alerts in 257,884 eligible updates on uniform delay. One of the controlled tenfold cases already had an ordinary warning, so 789 of the 790 detections were new. The already and new fields in results.json distinguish that overlap separately for each challenge. Natural alerts are not evidence that the instrument failed. These controlled trials do not establish a real fault rate or the proper response to a warning.

The expected clock limitations, the [earlier raw-score references](../budget216_flags_20261230/README.md) and all natural measurements are unchanged. Next compare reaction time and the cost of intervening when natural readings reflect a real change.

## Reproduction

Use the [preceding setup](../budget216_rolling_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AV=$V/budget216_injection_20261230
export PYTHONPATH="$PWD/$AV:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AV/check_injected.py"
python -B "$AV/injected_cases.py" "$REF" "$OUT/injection.json"
cmp "$AV/results.json" "$OUT/injection.json"
~~~
