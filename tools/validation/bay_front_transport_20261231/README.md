# Incoming freshwater changes the salt estimate more than the clock of the tide

At Antioch, excluding all the upstream readings because they were seven or eight hours old accounted for **97.45% of the squared salt error** in one test. That was just 48 of 284 measurements. Keeping the earlier freshwater background while using newer measurements to time the tide reduced Antioch's error from 4.59 to 0.80 psu. The effect reached Collinsville and Mallard Island too.

**Decision.** Test the separation of slow freshwater supply and fast tidal motion on new dates. Do not change the operating model. This study improved the amount of salt more than the arrival time. At the two independent sites, fewer of the daily rises and falls arrived within three hours. This is a failed timing criterion even where absolute salinity improved.

[Station-by-station errors](STATIONS.md) · [Initial plan](PLAN.md) · [Earlier receipts](RECOVERY.md) · [Upstream transfer](SEAM.md) · [Background clock](CLOCKS.md)

## What the comparison means

We withheld each gauge and tried to predict its hourly readings from earlier observations elsewhere. At Pier 15 and Pier 17 we withheld the entire shared mesh node. China Camp and Pier 15 never supplied any readings to the fits. Tiburon had no verification support. Fifteen gauges at fourteen distinct locations on the mesh contributed 4,165 salt readings and 4,166 temperatures. Each configured sensor contributed where available. Specific conductance was converted to practical salinity before averaging. A point measurement and a depth average can differ even when functioning correctly.

There were eleven starts, 19–29 December 2026 at 00 UTC, with 48 hours of predictions except the final 44 hours. We counted the earliest eligible forecast once per observed time. Regional errors are the square root of the mean of the station mean squared errors. Every gauge has equal weight. Three-hour changes require both readings in one lead band of one forecast. Error in the timing of a missed event is set to the entire window. The supporting files include overlap, lead-day, early and late subsets. The same dates were reused to investigate failures. No independent season has been tested.

The [daily reconstruction](../bay_supply_graph_20261231/plan.md) used contemporaneous observations. Its error answers a different question. The raw field here repeats an earlier lunar day from the uncorrected source at each node. We have no matching original NOAA forecast receipt for these tests. No independent head-to-head NOAA or DSM2 score or 14-day result follows. This experiment changes only how observations constrain a field at unseen locations. None of the separately sealed future trials was touched.

## Results

The table uses all 15 gauges. Absolute and change errors are in psu. The final two columns count the strongest three-hour rise and fall in each qualifying day, with 313 events at the 0.5 psu cutoff. The first three rows illustrate how donor support changes the problem.

| Inputs and method | Absolute error | Change error | Within 3 h | Missed |
| --- | ---: | ---: | ---: | ---: |
| Repeat previous lunar day from raw source | 10.250 | 2.520 | 134 | 107 |
| Original Bay donors and graph | 4.795 | 1.524 | 198 | 22 |
| Earlier receipts and Bay graph | 3.780 | 1.470 | 202 | 22 |
| Local tide phase | 3.757 | 1.395 | 205 | 22 |
| Blend of displacement and tide phase | 3.754 | 1.379 | 206 | 22 |
| Joined network carrying the whole signal | 2.645 | 1.458 | 195 | 35 |
| Joined network damping the upstream tide | 2.648 | 1.463 | 193 | 36 |
| Joined background with local tide phase | 2.624 | 1.395 | 205 | 22 |
| Also retain older upstream background | 1.869 | 1.395 | 205 | 22 |
| Plus full local shallow anomaly | 1.840 | 1.395 | 205 | 22 |
| Plus decaying anomaly instead | 1.870 | 1.395 | 205 | 22 |
| Plus renewed anomaly instead | 1.847 | 1.395 | 205 | 22 |

* **Supply.** Historical publication receipts restored an earlier regular conductivity record for Antioch at nine starts. It has narrower depth support than a complete station profile. It helped neighboring stations, but when Antioch itself was withheld, its error was 11.04 psu. Without an east-side constraint, the graph supplied virtually the same salt from Grizzly Bay and Benicia to three eastern stations.
* **Geometry.** We used 22 of the 25 native channel cuts, omitting three on gated channels. We discarded all gated channels, including those outside the cuts, with no inference about gate state. Projected intersections were within 21.1 m of the named Delta boundary. Each outer channel contributed conductance proportional to width times harmonic depth divided by wet length. Exchange is symmetric and a uniform concentration produces zero flux. This is an interpolation rule with a common diffusivity scale. It does not solve the time-dependent river mass budget. Seventeen upstream gauges connected to the marine mesh. DLC and FAL were on excluded channels, OLD was disconnected and MSL's element assignment had changed. A quarter- to three-quarter-element sensitivity placed regional joined background error between 2.623 and 2.625 psu.
* **Clock.** The upstream contribution at Antioch fell from about 82% to zero on 26 and 28 December. The aggregate squared error over these two starts was 5,825 out of 5,977 psu² with the strict six-hour rule. The additional arm allowed a mean for up to one 12-hour publication interval while retaining the original tidal fit on the Bay side. Requiring 16 hours of data span in the preceding 25 hours actually limits the age of the latest reading to nine hours. It recovered 36 upstream station histories and did not extend the life of tidal phase information. With this change the squared error over the same starts was about 28 psu². The joined background error fell from 4.13 to 1.15 psu at Collinsville and 3.11 to 1.29 at Mallard Island.
* **Shallows.** A full local anomaly, derived from the difference in the preceding source means, reduced error at China Camp and Pier 15 but hurt Martinez by over 5% against the earlier-receipt Bay graph. The alternative balancing estimated exchange with renewal over a lunar day improved 12 of 15 absolute errors with no absolute penalty over 5%. Its lead-day errors were 1.786 and 1.853 psu. It improved both independent sites a little. However, three-hour changes at Pier 15 and Pier 17 worsened by more than 5%. Both share a mesh node.
* **Timing.** Against the earlier-receipt Bay graph, the renewed alternative reduced mean timing penalty from 5.37 to 5.31 hours. Every one of the 11 quiet sign-windows still had a false alarm. The independent sites had 15 of 41 changes within three hours, down from 17. At the higher threshold of 1.5 psu, 136 of 225 arrived within three hours compared with 119, with 47 misses versus 63. For half-day events it improved 453 to 465 of 611 but raised false alarms from 45 to 46. The strongest rise in a day can change identity between successive tides.
* **Temperature.** Earlier publications restored 45 Bay donor histories. The temperature residual estimate reduced absolute error from 0.546 to 0.526°C, while increasing three-hour change error from 0.352 to 0.358°C. Using local water-level phase on the restored residuals reduced the mean timing penalty from 7.56 to 7.02 hours at essentially the same absolute error. There was no river extension test for temperature.

These scores do not show that every lagged measurement is safe to keep. A rapid pulse of freshwater arriving within the unobserved hours could reverse the conclusion. The next useful check is an untouched period covering both changing river supply and quiet tides, with forecasts fixed before observing outcomes. Test a prior uncertainty range for the freshwater background and inspect the shared pier cell against measurements on each side.

## Reproduce

`python -IB tools/validation/bay_front_transport_20261231/checks.py` verifies the published aggregates, station tables, chain of receipts, array counts and reported outage effect with the standard library. The JSON arrays follow the corresponding `methods` list. Clipping counters exclude the unmodified source. `timing.json` contains the original full station breakdown. `sensitivity.json`, `comparison.json` and `clock_scores.json` append the successive comparisons with the original controls intact. `receipt.json`, `recovered.json`, `coupled.json` and `clocks.json` identify inputs, geometry and the four exact frozen vector digests. Individual predictions and raw downloaded histories remain private.

To repeat every calculation, use the matching project Python environment and an empty private directory. Set `ROOT` to the experiment data tree. It must contain this checkout at `model`, the 31 December 01:15 UTC native issue at `native-cycle/versions/ours`, `mesh-history/bay/sf-bay-delta/{mesh.npz,archive}` and `mesh-history/store/fdmr.sqlite`. The corresponding frozen publication ledger belongs at `$ROOT/../scoring219/ledger/sf-bay-delta.sqlite`. Use immutable offline databases. The archive velocity and level records are two-hourly from 5 December 00 UTC. Interpolation stays inside each restart. Uncorrected quality fields end at the restart. The original retrieval clocks of these numerical fields are unavailable. This is why these are retrospective tests even though all station inputs have earlier receipts.

```sh
cd "$ROOT/model"
V=tools/validation
P="$V/bay_front_transport_20261231"
export PYTHONPATH="$P:$V/bay_exchange_boxes_20261231:$V/bay_current_layers_20261231:$V/bay_exchange_20261231:python:.:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
for script in origins timing recovery sensitivity coupled comparison clocks clock_scores audit
do
    python -BPs "$P/$script.py" "$ROOT" "$PRIVATE" || exit 1
done
```

Each builder writes new vectors and a receipt before any new score is calculated. Existing outputs are protected against replacement. The final audit regenerated all 1,320 forecast rows, full receipts apart from fresh seal clocks and digests, and all aggregate scores in memory against the private sealed study. It also tested recency, synthetic misses and exact linear lunar-day integration. An initial summary-counter labeling correction reproduced identical prediction bytes, and a reader error in the first joined-score invocation was corrected before scoring the same sealed vectors.
