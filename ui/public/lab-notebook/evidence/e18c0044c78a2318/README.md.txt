# A bounded, independent stream check

The [one-sided rule](../budget216_innovation_20261230/README.md) now has a separate standard-library implementation for research. It takes a stream of quarter-hour measurements for one gauge with signed discharge in m³/s. It retains at most 416 slots, corresponding to 104 hours, and knows no station name or provider. It does not load an archive, write a database or alter any observation.

## Replay

| Clock | Effective receipt batches with warm-up | New measurements after start | Supported decisions | Review flags | Differences |
| --- | ---: | ---: | ---: | ---: | ---: |
| Surviving final writes | 6,002 | 5,409 | 5,408 | 0 | 0 |
| Uniform 15-minute delay | 384,876 | 257,932 | 257,884 | 38 | 0 |

The independent replay agreed on receipt time, observation time, value, support, prior oscillation and ordinary warnings. It also agreed at every new advance in each of four controlled disturbance calculations. The surviving run included 593 late or historical-only batches that did not advance the station. The two clocks refer to many of the same measured observations. Agreement validates implementation only.

## Interface

Instantiate one ReviewStream per series. Call accept with UTC integer receipt seconds and a complete batch of pairs of UTC quarter timestamp and finite discharge. The caller supplies effective availability no earlier than observation. Same-receipt updates belong in a single batch. Late historical additions within the buffer update context for future decisions. A revision without a new latest measurement returns no decision. The implementation assumes one unambiguous value per measurement time per batch.

Each result keeps the original reading and reports insufficient_history, review or unflagged. A missing reference is not approval or denial of a reading. A review status is never a rejection. Neither the app nor the data pipeline invokes this tool. The [independent sensitivity limits](../budget216_offclock_20261230/README.md), especially around reversals and missing receipts, still apply.

## Reproduction

Use the [preceding setup](../budget216_inventory_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BW=$V/budget216_advisory_20261230
export PYTHONPATH="$PWD/$BW:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BW/check_advisory.py"
python -B "$BW/online_replay.py" "$REF" "$OUT/advisory.json"
cmp "$BW/results.json" "$OUT/advisory.json"
~~~
