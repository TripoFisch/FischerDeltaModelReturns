# Keep the reading, then follow the water

A map of the Delta can lose a valid temperature when the next record is blank. A parcel can also miss a branch when two paths trade flow between reports. These are different timing problems. This round changes only how the model reads a value at an exact time.

## The reading at a known instant

The [field format](../../../docs/format.md) says a missing neighbor must leave an exact sample alone. All three ordinary [reader paths](../../../crates/fdmr-compute/src/series.rs) looked up a second row even at a saved time. Multiplying a missing number by zero still produces a missing value. A field omitted by the next file could hide the current row entirely.

In the [registered comparison](protocol.md), four new regression tests failed before the repair and the negative control passed. All five now pass. The reader uses the current row alone at an exact timestamp. It still requires both rows for interpolation. An explicit timestamp comparison distinguishes an exact stored value from a value held inside a gap. We kept the old gap rules, quality data and wire format.

The [controlled survey](survey.rs) sends four consecutive days with 48 elements through the ordinary binary writer and loader, deliberately omitting a field each day after the first. This exercises three independent access paths on the same synthetic targets. Count targets once. For each path the [earlier reader](before.txt) lost 3,879 of 37,702 present values. Thirteen of the 3,770 intentionally missing numbers were classified as absent fields. The [revised reader](after.txt) matched all values and distinctions. Neither result changed the 13,824 genuinely absent fields or 55,152 midpoint tests. These frequencies depend on how many gaps we put in the test. They do not estimate real-world data availability.

The regression tests use the shared Rust library. The Python network binding does not expose a direct channel quality sampler. A separate native survey exercises the underlying field reader. No deployed browser or field instrument was used.

## Moving between samples

The [release-offset test](unaligned.md) starts a parcel in the center of a straight channel and compares a 37-minute trip with the known signed water passage divided by cross-sectional area. It includes both directions, six waves, both signs, three start minutes and eight second offsets. The published series, the held and limited probes from the [earlier study](../delta_flood_clock_20261230/README.md), a move split at record boundaries and a difference of cumulative volumes run through the same native tracer. The last two are experimental. They supply the current that would be requested by a reader aware of the interval. The probes deliberately supply values at the known numerical midpoints. They do not test a new file format.

The [5,760 individual tests](offsets.json) include two targets. The first uses all the source minutes. The second holds the true mean of each saved interval. The latter can match exactly while losing a reversal that took place inside a quarter hour. At minute resolution, the integrated and split approaches each missed zero of 576 positions by more than 10 centimetres. At quarter-hour resolution both missed 284 against the minute solution and none against their stored means.

The [fork test](forks.md) changes how a constant ten cubic metres per second divides. Arrivals at 5, 20, 40 or 55 seconds fall on either side of a change at 10, 30 or 50 seconds. Reversing time and flows gives matching known source routes. The [three-seed trials](forks.json) distinguish a full closure, a change from 80 to 20 percent, and an even split. The volume-mean method gives the right total but divides all releases in a minute the same way. A cut at the change eliminates incorrect routing on full closure, using 72,000 parcels per method in that control. This requires knowing when the change took place. An idealized instantaneous switch cannot establish when a particular gate operated.

## Reproduction

Use an ordinary Rust toolchain, the project environment with its rebuilt native Python binding, and a checkout including the earlier local revision used by the [paired reader script](reproduce.py). From the repository root run the [offset](offsets.py) and [split](forks.py) drivers. The [saved checks](checks.py) and [table](summary.txt) are also usable without the native build or earlier checkout.

```sh
D=tools/validation/delta_series_samples_20261230
scratch=$(mktemp -d)
export PYTHONPATH="python:tools/validation/delta_flood_clock_20261230:tools/validation/delta_flood_tracer_20261230:$PYTHONPATH"
cargo test --locked -p fdmr-compute --lib exact_sample
python -I "$D/reproduce.py" "$scratch"
python "$D/offsets.py" "$scratch/offsets.json"
python "$D/forks.py" "$scratch/forks.json"
for file in before.txt after.txt offsets.json forks.json; do cmp "$D/$file" "$scratch/$file"; done
python -I "$D/checks.py" "$scratch"
```

Omit the scratch argument on the last line to check the saved results. The four earlier timing study files also reproduced without any changes after rebuilding the native reader.
