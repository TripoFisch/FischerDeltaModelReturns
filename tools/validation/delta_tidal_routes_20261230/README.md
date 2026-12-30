# A file boundary should not move water

One tide was written two ways. The first set of files crossed midnight. In the second set the same tide started seven hours later and fit in a single file per field group. We shifted parcel releases and every evaluation time by the same amount. For a given seed the engine should see the same water either way.

Only **24 of 90** checkpoints had identical parcel positions under the original settings. After preserving cross-sectional areas and external transfers at the existing 32-bit precision, **90 of 90 matched**. This changes how the solver's transport writer stores water. It does not change the hydraulic solution, file specification, older published files, quality fields or the public clock.

## What failed

The writer used one 16-bit integer scale per field per day. The largest channel on that day set the spacing of possible areas, even for narrow channels. Changing an area changes velocity at fixed discharge. Similarly the largest inflow set the spacing for every tributary. Among 53 quarter-hour rows in each trial, the original files lost 795, 795 and 1,087 nonzero external quantities in the respective histories. These counts include repeated values. They are not counts of distinct stations. Maximum speed differences from area rounding ranged from 0.0063 to 0.0092 m/s.

Saving area alone gave 83 exact comparisons. Saving only external quantities gave 24. Both changes together protected every recorded comparison. All original 32-bit values also decoded identically across the two layouts. A manufactured contrast between very large and small waters failed four tests in the original writer and passed all four after the repair.

The cost matters. At quarter-hour sampling, compressed test water over thirteen hours grew from about 283 kB to 342–344 kB. Raw bytes rose from 549,428 to 758,460. This excludes water quality, geometry and disconnected dry cells. We used zlib level 1 on each actual test file, not a live browser transfer. It is worth testing a more compact representation later. Smaller integer steps alone cannot guarantee a consistent replay.

## A longer trial for the tidal clock

Read the [first plan](protocol.md), [precision investigation](precision.md), [independent draws](seeds.md) and [tables](summary.txt). The three fingerprints identify existing model water, not independent forecasts. No new station observations enter this experiment.

* Use the middle supported midnight on each of the three [development histories](../delta_event_clock_20261230/README.md). Track 3,318 unit parcels from all 553 channels in both directions for thirteen hours without dispersion. Compare the first, third, sixth and a half, tenth and thirteenth hours. The two attached grids have zero exchange. We omit those cells after verification.
* Compare with five-minute flow held over its own interval. Like the [short test](../delta_routing_codec_20261230/README.md), the held-flow harness supplies the exact minute midpoint on a 30-second grid. That grid is for testing. The ordinary clocks are end samples at 15 or 5 minutes. The centered control advances the 15-minute flow clock by 150 seconds. The limited and curved reconstructions keep detailed rates at sensitive junctions. One control also reduces the frequency of volume records.
* For each location count parcels in one channel, one pool or the common exit. The finer count divides each channel into ten equal parts. The distribution distance is half the sum of absolute count differences divided by the release count. The mass gap is the absolute difference in fractions that exited. Every trajectory checks live count against remaining mass. Exact endpoint comparisons hash channel IDs and positions in their reported order. Repeated locations at a checkpoint do not prove two underlying paths were identical throughout.
* With the same random seed, different arrivals can change which parcel gets the next random number. Also compare all distinct seed pairs. To estimate squared differences between the underlying endpoint probabilities, take the mean dot product between the count differences for distinct paired seeds and divide by the squared total released. This removes the self-product of a noisy draw. An estimate can be negative. Retain it with the full range after leaving each seed out. These are sensitivity tests, not independent field replications.
* The old set is the original daily encoding, both is the repaired writer, more is the twelve independent seeds with the repair and joint includes all eighteen. Pool counts in consecutive groups of 1, 2, 3 and 6 seeds. The summary compares the six-seed groups in each set. Full results for [October 18](10-18.json), [November 2](11-02.json) and [November 19](11-19.json) include the initial failures, both independent encoding changes and the corrected comparisons.

## Reproduction

The saved tables need only standard Python. Full tests require the project environment with the native extension and the same trusted, private development cache in INPUT. Run the [previous flow comparison](../delta_routing_codec_20261230/compare.py) first for each date to create the index and arrays in CACHE. The scripts verify the source water fingerprint. The reports include the digests of the intermediate arrays. The old switch explicitly restores the previous flags. To repeat the earlier short parcel experiment verbatim, use the source at aa726678d, before this repair.

```sh
D=tools/validation/delta_tidal_routes_20261230
python -I "$D/checks.py" | cmp "$D/summary.txt" -
export PYTHONPATH="$PWD/$D:$PWD/tools/validation/delta_routing_codec_20261230:$PWD/tools/validation/delta_event_clock_20261230:$PWD/python:$PYTHONPATH"
python -m pytest -q python/tests/test_reach_precision.py
work=$(mktemp -d)
mkdir "$work/both" "$work/factor" "$work/more" "$work/receipts"
for day in 10-18 11-02 11-19; do
  for mode in reference sample limited; do
    python "$D/precision.py" "$INPUT" "$CACHE" "$work/factor" "$day" "$mode" factor
  done
  for mode in reference sample limited curve five limited_coarse center; do
    python "$D/precision.py" "$INPUT" "$CACHE" "$work" "$day" "$mode" old
    python "$D/long.py" "$INPUT" "$CACHE" "$work/both" "$day" "$mode"
  done
  for mode in reference sample limited curve five; do
    python "$D/seeds.py" "$INPUT" "$CACHE" "$work/more" "$day" "$mode"
  done
done
python "$D/analyse.py" "$work" "$work/receipts" "$CACHE"
python "$D/pooled.py" "$work" "$work/receipts"
for f in "$D"/*.json; do cmp "$f" "$work/receipts/$(basename "$f")"; done
```
