# Reviewing older readings when a packet arrives

The [four checkpoint trial](../budget216_batch_20261230/README.md) often injected a disturbance near the beginning of an hourly packet. To remove that timing preference, this experiment challenged the other measurement times across the same 34 gauge keys and seven open starts. A warning gets credit only when an artificial change of at least 5 m³/s produces a new warning at the affected reading. Each test is independent of other injections.

## Current and historical warnings

Review each incoming packet in measurement order using only the earlier evidence available by that arrival. Only the newest advancing measurement can issue a current warning. A warning about an older reading is historical even if it is a new discovery. No measurement or score changes.

| Clock | Mean delay in minutes across all arrivals | Current / all natural warnings | Tenfold current / all detections / challenges | Zero current / all detections / challenges |
| --- | ---: | ---: | ---: | ---: |
| 15 minutes | 15.0 | 38 / 38 | 254844 / 254844 / 254948 | 194437 / 194437 / 194799 |
| Hourly | 37.7 | 12 / 38 | 65853 / 254844 / 254948 | 50578 / 194437 / 194799 |
| Three hours | 97.6 | 5 / 38 | 21999 / 253535 / 253639 | 16856 / 193457 / 193819 |
| Surviving writes | 2057.2 | 0 / 6 | 5352 / 34601 / 34608 | 4565 / 29707 / 29734 |

Both imposed cases cleared the registered detection and additional historical coverage thresholds. Synthetic clocks start at 15 minutes plus any wait to the next packet boundary. The three-hour schedule admits fewer observations before the end. Of its 256,615 submitted readings, 48 lacked context. They stay in the accounting.

The surviving write times differ from first receipt. Their 34,746 arrivals included only 5,409 advances, which averaged 55.4 minutes late. Six historical alerts occurred at keys 11374000, FSB, 11303500 and MST. These are unverified warnings. An old write might reflect a correction of a previously available sample. Long final-write lag cannot establish ordinary provider latency.

The experiment separates the benefit of reviewing the entire packet from the much smaller set eligible for a current alert. Neither synthetic successes nor natural alerts establish an operational fault rate. Seek original first receipts and revision histories before recommending deployment.

## Reproduction

Use the [preceding setup](../budget216_batch_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BR=$V/budget216_packetreview_20261230
export PYTHONPATH="$PWD/$BR:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BR/check_packets.py"
python -B "$BR/packet_history.py" "$REF" "$OUT/packetreview.json"
cmp "$BR/results.json" "$OUT/packetreview.json"
~~~
