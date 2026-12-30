# When a flood arrives between two records

The flow solver accounts for water over each step. The browser sees an occasional record. A flood pulse can pass entirely between those records. Even if we send the correct total, averaging an incoming and outgoing tide together can hide both trips. Here the water calculation never changes. Only the times used to pass that water to the tracer change.

## What was compared

The [water contract](../../../python/fdmr_plugins/transport/state.py) gives a mean over the step ending at the record. The [day writer](../../../python/fdmr_plugins/transport/reach.py) can select every fifth or fifteenth record. The [network tracer](../../../crates/fdmr-compute/src/network/routing.rs) interpolates the fields at the middle of its steps. Volumes are indeed point samples. The timing convention for instantaneous data from other writers should remain untouched.

In the [first pair of studies](protocol.md) the published control goes straight through that writer. The other options average signed flow, then either interpolate successive averages, hold each average over its own interval or reconstruct a slope within each interval. The last uses the smaller same-sign neighboring difference and limits slopes to avoid a new sign reversal. Every variant uses the native implementation shared with the browser. We encode probes at half minutes so the engine sees exactly the intended flux at minute midpoints. Storage interpolates between saved endpoints. This emulation depends on minute-aligned releases and steps. It cannot measure bandwidth savings or decide what a release between two probes should do.

The [straight channel](straight.json) crosses UTC midnight. Its area is 10 square metres and velocity is uniform in space. Each minute the true displacement is the water passed divided by area. The exact endpoints for the held and limited reconstructions agree to less than a millimetre. At fifteen minutes both still miss motion within the interval. Blindly averaging first and interpolating the averages can be worse than taking the last sample.

The [bank files](banks.json) use the [earlier hydraulic experiment](../delta_flood_tracer_20261230/study.py). We run the same one-minute water through five surfaces, two numerical schemes, releases at six times and three seeds. Each release has 1,000 parcels on either side of the junction and unit mass in all. The [comparison](table.txt) reports errors relative to holding the complete minute means. Water residuals use summed face exchanges and storage changes before file rounding. Gross error sums absolute differences in total inward bank volume across ten runs. Occupancy error is the mean absolute difference in parcel count at minute marks. An empty cell on the fine grid can look wet on the interpolated grid. A dry parcel-minute counts one particle sampled once, not a distinct release or an observation from the field.

## An alternative to keeping every minute

The [adaptive test](impulse.md) keeps a common clock across the entire small network. In each quarter hour, the passage rule picks two additional times minimizing the largest absolute error in cumulative volume through any channel end or face. The edges rule keeps all changes in the sign of those flows, including starts and stops, and brackets every wet or dry transition using a volume threshold of one billionth of a cubic metre. The combined rule keeps both sets. An independent [count control](budget.md) holds the number of pieces in each quarter fixed and either spaces them evenly or optimizes passage error by dynamic programming.

[Results](partitions.txt) include both one-hour and ninety-minute waves. With the combined clock, no release switched between reaching and missing the floodplain. The two equal-count alternatives made 18 and 24 wrong entry decisions respectively over 360 releases each. They sampled 88 and 6 dry parcel-minutes respectively. Combined sampling preserved gross flow and reduced occupancy error in both schemes on both waves. It did not always give the best final count. The direction-only rule lost to optimized timing for mean counts on the shorter wave. For method names, both means the combined clock. A suffix of even or minimax identifies its matched control.

The combined schedule needed 562 pieces across twenty runs, against 1,500 one-minute pieces. A larger connected network could need a cut almost every step. Storage costs for extra timestamps are excluded. There are no external withdrawals, live browser runs, observed travel times, protected dates or independent forecasts here. The minute reference itself is a numerical approximation. Retain these as reproducible research cases. Before touching production, test unaligned and backward motion, real network timing density, coordinated storage and flows at every connection, payload size and old files.

## Reproduce from the repository root

Use the native Python binding built from the accompanying source and the ordinary model Python environment. The three drivers use [the same minute integration](experiment.py). The [adaptive](adaptive.py) and [matched](matched.py) drivers use up to three workers. The two checks need only the standard library.

```sh
D=tools/validation/delta_flood_clock_20261230
scratch=$(mktemp -d)
export PYTHONPATH="python:tools/validation/delta_flood_tracer_20261230:$PYTHONPATH"
for script in experiment adaptive matched; do python "$D/$script.py" "$scratch"; done
for file in straight banks adaptive matched; do cmp "$scratch/$file.json" "$D/$file.json"; done
python -I "$D/checks.py" "$scratch"
python -I "$D/compare.py" "$scratch"
```

For a saved check, omit the scratch argument from both commands. [Adaptive counts](adaptive.json) and [matched counts](matched.json) preserve the sample series. The [clock check](checks.py) and [partition check](compare.py) also verify closed controls and mass.
