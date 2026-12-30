# The missed zeros did not coincide with observed reversals

The [controlled challenge](../budget216_injection_20261230/README.md) left three large imposed zeros undetected by the relative warning. An initial suggestion that all three were near slack water failed the test. The comparison used the original recorded discharge around each event. The artificial zero was supplied only to the detector in the earlier trial.

| Freeport timestamp, UTC | Previous magnitude | Actual magnitude | Prior 90th percentile | Sign change within two hours |
| --- | ---: | ---: | ---: | --- |
| October 21 at 08:00 | 136.49 | 127.43 | 356.79 | None |
| November 3 at 08:00 | 38.79 | 46.44 | 349.71 | None |
| November 5 at 08:00 | 155.18 | 131.11 | 328.48 | None |

Values are m³/s. Each four-hour interval contained all 16 consecutive pairs. Only the middle case had both endpoints within one quarter of the previous flow scale. All three observations were large enough to matter. A phase or scale comparison must stand on its own measured evidence. These were synthetic faults. No actual zero or faulty sensor is inferred.

## Ordinary warning behavior

On the simulated 15-minute clock all 58 natural alerts received another update 15 minutes later. One went back near the earlier value, twelve stayed near the changed value and 45 were in neither category. The full raw one-hour error was 70.79 m³/s over 232 paired targets. Replacing the reading immediately with its predecessor helped seven decisions and hurt 51, bringing RMSE to 71.46 m³/s. Across CDEC it harmed all ten decisions. Earlier readings are therefore unsuitable as a blanket correction.

Under surviving reports only two natural relative warnings were possible, both at USGS 11374000. Their follow-up waits totaled 8,367 seconds. Holding the prior reading harmed both decisions, moving combined one-hour error from 4.18 to 5.22 m³/s. All natural records and raw scores remain unchanged. The full event list reports only station, time, changes and follow-up evidence.

## Reproduction

Use the [preceding setup](../budget216_coherence_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AZ=$V/budget216_misses_20261230
export PYTHONPATH="$PWD/$AZ:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AZ/check_misses.py"
python -B "$AZ/event_misses.py" "$REF" "$OUT/misses.json"
cmp "$AZ/results.json" "$OUT/misses.json"
~~~
