# Keep a late reading separate from the current forecast

Older measurements can warrant review even if the latest measurement is ordinary. The [full-history comparison](../budget216_packetreview_20261230/README.md) used an unlimited reference. This study asks what a bounded, chronological implementation can recover.

## Results on unchanged measurements

| Effective clock | All batches including warm-up | Post-start arrivals | Latest advances | Historical only | Too old to review | Historical warnings | Current warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Surviving final writes | 6,002 | 34,746 | 5,409 | 29,143 | 194 | 6 | 0 |
| Simulated three-hour packets | 33,198 | 256,615 | 22,219 | 234,396 | 0 | 33 | 5 |

Every current report matched the [original standalone stream](../budget216_advisory_20261230/README.md) exactly. Across all gauges, warning counts agreed with full-history review. One otherwise reviewable surviving reading and 48 simulated ones lacked enough context. Separately, 194 older writes at gauge 11303500 fell outside the conservative retention guard. Those had support in the unlimited version and raised no warnings there. The bounded method reports their measurement times as unreviewed. Later work should retain this explicit count.

## Standalone use

Instantiate PacketStream separately for each gauge. Supply one complete receipt batch with strictly increasing UTC receipt seconds. Supply signed m³/s and UTC quarter-hour measurement stamps as in ReviewStream. Return values distinguish current, historical and outside_retention. A revision received today is reviewed today. Older warnings never masquerade as current conditions. All inputs remain unchanged.

The reference current stream holds at most 416 quarter slots. The additional audit history peaks at 832 slots, with temporary storage for the current packet. It permits 104 hours of context and another 104 hours for delayed arrivals relative to the previous newest measurement. Inputs belonging to one receipt are sorted into measurement order. The test checks an older warning against contradictory newer observations, invalid clocks, same-batch duplicates, revisions, buffer bounds and the precise cutoff.

Review is advisory only. Warning count agreement on the same archived series cannot prove that any gauge is broken. Final-write times cannot reconstruct first availability. This research tool is separate from application code and makes no change to forecasts, measurement eligibility or public scores.

## Reproduction

Use the [preceding setup](../budget216_packetreview_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BS=$V/budget216_packetstream_20261230
export PYTHONPATH="$PWD/$BS:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BS/check_packet_stream.py" "$BS/check_packet_context.py"
python -B "$BS/verify_stream.py" "$REF" "$OUT/packetstream.json"
cmp "$BS/results.json" "$OUT/packetstream.json"
~~~
