# Holland Cut and the memory of the initial conditions

Where does the excess suspended material come from? The pressure and direction adjustments in the [Franks Tract experiment](../delta_franks_coupled_20261230/paired.md) improved the 553-channel replay only slightly. Use that paired route unchanged for every test. Require identical hydraulic checks, input hashes, reference channel concentrations, initial inventories and reference optical scores. This isolates what changes when the available material changes.

Use 17,745 quarter-hour optical estimates, including 3,892 at Holland. The centered analysis uses the same 3,682 Holland readings within 25-hour blocks with at least 90 pairs. Keep sparse Old River support. Use October 18 and November 2 at 08:00 UTC for 336 hours each, November 19 at noon UTC for 332 hours, all 2026. These are revised historical data and turbidity converted to an estimate of suspended sediment, not direct collection of suspended solids. Averages give equal weight to available dates within each site and then equal weight to sites. No validation reading supplies the model.

See the [interventions](plan.md) and [conditioning plan](cycle-plan.md). A retained bed remains inside the system ledger, unavailable for erosion. Newer material may still settle and return to suspension. Source removal retains the water flux and export of suspended sediment. These deliberately extreme calculations bound responses inside the model. They do not identify the source of real particles.

For each sample the paired run P, the start with no initial material B, and the case with only the initial material S give an order-averaged contribution of (S + P − B) / 2 for initialization and (B + P − S) / 2 for incoming supply. Removing both gives zero. This accounting splits the interaction P − S − B equally. The sign of a difference in [results](results.json) is control minus intervention. Directly computed site errors, weekly results and direction of changes are in the [score summary](summary.json).

## What changed

Root mean square errors in proxy mg/L follow the same dates in order. Five-site columns report mean absolute and root mean square error. Decimal places distinguish runs, not instrument precision.

| Test | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE |
|---|---:|---:|---:|---:|---:|
| Paired pressure and direction | 1.7910 | 3.7630 | 3.1128 | 3.5008 | 6.2600 |
| Start empty | 1.6252 | 1.5996 | 1.4092 | 4.6712 | 7.1800 |
| No drainage sediment | 1.7261 | 3.6746 | 2.9059 | 3.4869 | 6.2998 |
| No new sediment after issue | 1.7150 | 3.6958 | 2.4520 | 4.1760 | 7.0364 |
| Retain old local bed | 1.7903 | 3.7620 | 3.1124 | 3.5006 | 6.2598 |
| Retain old bed network-wide | 1.4270 | 3.0740 | 2.5420 | 3.5282 | 6.3203 |
| Only initial sediment | 1.5306 | 3.5457 | 2.0543 | 4.5871 | 7.3595 |
| Retain old bed in 120, 121 and 264 | 1.7313 | 3.7234 | 3.0124 | 3.4821 | 6.2452 |
| Repeat twelve tides with bed | 0.9044 | 1.9534 | 1.9355 | 3.4579 | 6.2202 |
| Repeat twelve tides without bed | 0.8347 | 1.7326 | 1.5478 | 3.5657 | 6.3168 |
| Last Holland reading | 0.5564 | 0.8228 | 0.5063 | — | — |

The starting concentration was uniform at 15.02, 20.79 and 17.21 estimated mg/L. The mean modeled concentrations at Holland were 3.21, 4.86 and 4.91 against optical estimates of 1.98, 1.67 and 2.42. The initial inventory accounted for 2.81, 4.59 and 3.50 of those modeled means. Even in week two its contributions were 2.36, 3.48 and 2.63 against 0.56, 0.37 and 1.92 for incoming material. The late November supply clearly matters as well.

Against the paired control only retaining the old bed on the three supply branches passes every numerical error check. It is an artificial way of localizing sensitivity. Its largest site-period loss is 0.079% in mean absolute error at Rio Vista in October. The [two earlier references](references.json) also admit the paired and local old bed runs. Relative mass discrepancies across all 30 replays stayed below nine parts per billion.

The repeat with bed improves Holland's three-date average from 2.889 to 1.598. Root mean square errors of departures within the 25-hour blocks fall from 1.187, 1.694 and 1.671 to 0.824, 1.191 and 1.313. That does not justify adoption. The four-site error outside Holland rises from 7.103 to 7.376. At Rio Vista on November 2 the mean absolute error rises 41.8%. Excluding the bed worsens the Rio Vista loss to 47.9%. The repeated tidal sequence changes suspended stock on returning to the original volumes by +929, +403 and −436 tonnes. Keep this separate from within-run closure. The next physical test should address the missing continuous pre-issue state and the reversals in performance across the network.

## Reproduce

Use verified input folders from the prior [coupled replay](../delta_franks_coupled_20261230/README.md) and its matching native analysis environment. W contains trusted serialized inputs. LOWER contains the [terrain arrays](../delta_franks_219_20261230/README.md), OBS the [optical archive](../delta_mud_clock_20261230/README.md) and OUT is an empty directory. Run here.

```sh
export PYTHONPATH="$PWD/../delta_franks_coupled_20261230:$PWD/../delta_franks_219_20261230:$PWD/../delta_franks_ports_20261230:$PWD/../delta_franks_loop_20261230:$PWD/../delta_franks_channels_20261230:$PWD/../delta_franks_momentum_20261230:$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
mkdir -p "$OUT"
for d in 10-18 11-02 11-19
do
    python sources117.py "$W" "$LOWER" "$OUT" "$d"
    python precondition.py "$W" "$LOWER" "$OUT" "$d"
done
python evaluate117.py "$OUT" "$OBS" "$OUT" paired bare no_drain no_new old_local old_all seed_only old_arms cycle suspension
python references117.py "$OUT"
cmp references.json "$OUT/references.json"
cmp results.json "$OUT/results.json"
cmp summary.json "$OUT/summary.json"
python check117.py
```
