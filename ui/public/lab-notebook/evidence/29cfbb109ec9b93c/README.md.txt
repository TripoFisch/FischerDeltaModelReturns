# Why a map can miss a turn of the tide

A five-minute river calculation describes the water that passed **during** those five minutes. Placing that value at the end of the interval makes moving water respond late. Taking just one such value every 15 minutes also discards the other two. We asked if the missing motion could be restored affordably. These are development replays against the solver. Actual water, fish movements and forecast skill remain untested.

In the native parcel engine, the average discrepancy in the distribution of endpoints along channels fell from **7.94% to 1.31%**. The more precise stream used **48.34% to 48.71%** of the bytes of the full five-minute flow stream. It cost about **29% more** than one sample per quarter. This compares the same transfer columns and compression choices across alternatives. It does not predict the total size of a web page. The public file format and map remain unchanged.

See the [original plan](protocol.md), [second tests](followup.md) and [results by start and direction](results.txt).

## How the reconstruction works

Start from the [previous timing audit](../delta_event_clock_20261230/README.md) on 4,016 complete quarter hours. Use one sign convention for all active arms of each junction. Save the mean for each quarter, except where three original values are needed. Reconstruct a straight change using the difference between the adjacent quarter means divided by six. Subtract that increment at the first five-minute interval and add it at the last. Keep day edges flat unless the checks restore detail. This is a transformation of a completed model run. It uses no future measurements.

* **flat** uses a constant mean with the earlier joint checks for reversals, forward shares and storage. In reverse the largest error in branch probabilities reached 69.85 percentage points.
* **slope** adds the trend, every individual sign and a check on reverse as well as forward probabilities. The trial failed one predeclared limit. On November 19, the worst imbalance at an interior junction rose by 0.000772 cubic metres per second.
* **limited** checks the change in residual at each interior junction before encoding. Where the difference exceeds 0.0005 cubic metres per second, save all three rates for the whole junction. Propagate storage checks across affected neighbors. **curve** adds the second difference of the three means divided by 54 at each end and subtracts twice that from the center. This preserves the mean and reproduces a quadratic in time away from the edges. Both pass the numerical tests. The straight version gives slightly closer overall endpoints. The curved version saves slightly more bytes.
* A split error is half the sum of absolute differences in outgoing fractions, counting waiting as an outcome. Reverse the sign of the flows to check the reverse split. The largest local change in storage is relative to contemporaneous solver volume. Changes are compared with the original residual, which can be nonzero. These archived runs predate the [pump timing correction](../delta_pump_clock_20261230/README.md). No dry floodplain becomes wet in these tests. Both grids carry zero exchange, so the trials cannot validate a flood.

The [daily stream](packet.py) stores the UTC start, dimensions, method, active column indices, a packed bit for each interval and transfer that needs detail, and either one or three little-endian single-precision rates. For the complete and sampled controls every rate is explicit. The identifiers refer to the common network layout. The first sample control also assumes the prior endpoint is available as in a continuous stream. The decoder for a guarded stream needs only the current day. Test both ordinary bytes and corresponding bytes grouped together before zlib level 1. Count the entire compressed buffer. Require identical reconstruction after decoding. Costs exclude static geometry, all volume and quality fields and transport overhead. This research reader expects trusted model data.

## What moved

For each history [the movement test](motion.py) uses the first available hour and four hours selected for many sign changes. In each hour release four unit parcels at 5%, 50% and 95% of each of 553 channels, 6,636 in all. Run forward, then separately backward, with three common random seeds and no dispersion. The 13 alternatives each have 90 runs. The same native day writer, binary reader and parcel engine are used throughout. Omit only the detached floodplain cells after verifying zero exchange. Withdrawals remain in the water budget, without distinguishing individual pump destinations.

The reference applies each original mean during its own five minutes. To test these rates on an engine with minute steps we supply exact midpoint values on a 30-second test grid. This denser grid is a harness, excluded from the compression statistics. Volumes interpolate linearly between solver levels of storage. The two original sample controls read their usual spacing and interpolate. Two extra trials retain only quarter-hour volume snapshots. The three centered trials advance the time at which flow alone is evaluated by half of the interval that the value represents. Endpoints are held where necessary.

A place means one channel, one pool or a common exit category. The finer measurement divides each channel into ten equal parts. Compare counts by summing absolute differences and dividing by twice the number released. The reported percentages are distribution distances. Individual parcel identities are not matched. The mass difference compares the fractions already gone. Every run checks live unit count against remaining mass. Outside channels includes pools and exits. A group passes the movement comparison when mean location and bin differences both beat both sampled schedules and mean mass discrepancy rises by at most 0.1 percentage points. Some individual seed differences are larger. Changes at a fork can alter subsequent random draws. The small differences between the two best methods need broader trials.

## Reproduce

Use Python for saved summaries, and NumPy and pytest for structure tests. For full replay use the project environment with SciPy, the native extension, and INPUT pointing at the same trusted private development cache. The [input reader](../delta_event_clock_20261230/archive.py) checks the three receipts before loading. Never use untrusted serialized data. Compressed sizes may depend on the zlib version.

```sh
D=tools/validation/delta_routing_codec_20261230
python -I "$D/checks.py" | cmp "$D/results.txt" -
export PYTHONPATH="$PWD/$D:$PWD/tools/validation/delta_event_clock_20261230:$PWD/python:$PYTHONPATH"
python -m pytest -q "$D/test_packet.py"
scratch=$(mktemp -d)
for day in 10-18 11-02 11-19; do
  python "$D/compare.py" "$INPUT" "$scratch" "$day"
  python "$D/motion.py" "$INPUT" "$scratch" "$day"
  cmp "$scratch/$day.json" "$D/$day.json"
  cmp "$scratch/motion-$day.json" "$D/motion-$day.json"
done
```
