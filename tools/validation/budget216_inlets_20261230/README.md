# The measured quantity at each Delta boundary matters

This experiment calls the [existing fallback](../../../python/fdmr_runner/delta.py) only on an inert in-memory list of previously archived gauge readings. The lists end at the prescribed cutoff. External river forecasts are disabled, with no operational publication or network access. [Both flow definitions](../../../regions/sf-bay-delta/dsm2.toml) are checked before comparison. This is a conditional retrospective fallback test. We cannot score a missing agency forecast against these methods.

The comparison uses the last accessible reading at Vernalis. Freeport uses the final accepted centered 25-hour mean, whose effective time is 49 quarters before the final observation in an uninterrupted history. The last held value is verified against its actual contributing samples. After cutoff the simulated incoming feeder flow carries the same weighted transit hypotheses as earlier experiments, recomputed on the quarter-hour grid. The projected change is measured relative to the arriving signal at the exact time underlying the outlet hold.

## What the measurements support

At the original one-hour reporting delay, the target is each observed quarter after issue in the next 336 hours at Vernalis. At Freeport, every one of the 100 readings for a centered mean must occur inside the verification period, with no imputation. This excludes the first 50 and final 49 centers per start, plus any other windows affected by a missing value. The nominal first day at Freeport represents only 11.5 hours per start. Rates below are root mean square errors in m³/s.

| Boundary and interval | Covered hours | Existing hold | Fixed paths | Inferred mixture | Stable step |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vernalis first day | 168 | 4.452 | 2.526 | 1.968 | 1.925 |
| Vernalis full period | 2,343.75 | 11.330 | 11.233 | 11.185 | 10.943 |
| Freeport available first-day centers | 80.5 | 43.231 | 29.720 | 29.441 | 24.755 |
| Freeport full centers | 2,153 | 65.544 | 63.421 | 63.652 | 65.613 |

The step rule improved seven Vernalis starts on day one and five over two weeks. The fixed paths improved all seven Freeport starts on the first-day centers and six over two weeks. The inferred path weights alone improved only four starts at Freeport over the full period. All three rules had to revert to the original hold at Freeport on November 19 when the upstream and receiving measurements were delayed by 6, 12 or 24 hours. No rule met both inlet screens.

The volume terms in results.json are in million m³ over the predictable center-time range. The filter field records the difference between averaging the projected wave and taking its instantaneous rate. It is a timing redistribution, never a true new water source. The residual closure field is relative. Minimum rates are m³/s. Daily target counts and error bands use the same conventions as the [stress checks](../budget216_stress_20261230/README.md). All 100 relative quarters refer to times from 50 quarters before to 49 quarters after the displayed center inclusive.

## Reproduction

Use the [preceding setup](../budget216_bank_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
WQ=$V/budget216_inlets_20261230
export PYTHONPATH="$PWD/$WQ:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$WQ/check_hold.py"
python -B "$WQ/actual_hold.py" "$REF" "$OUT/inlets.json"
cmp "$WQ/results.json" "$OUT/inlets.json"
~~~
