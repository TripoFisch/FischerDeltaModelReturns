# The first packet can hide an earlier bad value

The [standalone review rule](../budget216_advisory_20261230/README.md) only advises on a new latest measurement. This test asked whether a suspect earlier observation in a shared packet would ever be seen. Under artificial 15-, 60- and 180-minute delivery packets, every submission had at least 15 minutes of latency. No earlier estimate was rewritten.

## Scheduled single-measurement challenge

All 795 selected updates were present. The detector saw no natural alerts at these particular scheduled points. Substantial means an imposed change of at least 5 m³/s. A current warning receives credit only on an actually affected new latest sample. An isolated older reading can receive an independent historical review on receipt, never beforehand.

| Packet | Mean wait in minutes | Scheduled value still current | Tenfold current detections | Zero current detections |
| --- | ---: | ---: | ---: | ---: |
| 15 minutes | 15.0 | 795 | 790 of 790 | 601 of 601 |
| 60 minutes | 60.0 | 32 | 32 of 790 | 28 of 601 |
| 180 minutes | 79.2 | 24 | 24 of 790 | 24 of 601 |

Reviewing the initial measurement in the historical packet, using only earlier measurement context available then, identified the 790 and 601 controlled cases on each clock. This is the earlier development schedule. Many checkpoints coincide with the first quarter of a new hourly packet, strongly favoring this discrepancy. Test all positions before estimating a general benefit.

## A longer simulated disturbance

When a tenfold change lasted three measured hours instead of one reading, 789 substantial inputs remained visible at the end of the first hourly packet. Only 43 raised a new warning then. Previous altered points within that packet could already have become the comparison level. The analogous count was 35 on three-hour reporting. The three-hour packet gave four isolated tenfold cases where a nominally new warning referred to a subsequent unaltered value. These were counted separately and never credited as detection.

A review of the historical packet may be useful for quality assurance. It cannot make a measurement appear earlier or turn an old reading into a current condition. These scenarios neither establish a real fault rate nor estimate how any provider actually batches its feed.

## Reproduction

Use the [preceding setup](../budget216_hours_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BP=$V/budget216_batch_20261230
export PYTHONPATH="$PWD/$BP:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BP/check_packet.py"
python -B "$BP/packet_cases.py" "$REF" "$OUT/batch.json"
cmp "$BP/results.json" "$OUT/batch.json"
~~~
