# Holland Cut and the sediment that comes back off the bed

The main error in the **size of the simulated tide-driven swings** reaches Holland Cut through its connections to other channels. At 15-minute intervals, though, the local bed also moves a lot of sediment. Slowing its return throughout the Delta reduced error at Holland Cut on all three open replays. It also made other gauges worse. **Keep the model unchanged.**

![Departures from 25-hour means and two ordered erosion tests](holland.png)

## What was actually measured?

Use the [existing CDEC optical archive and screening](../delta_mud_clock_20261230/README.md), its exact UTC quarter-hours and pre-existing [regional conversion](../../../regions/sf-bay-delta/dsm2.toml). These are measurements of turbidity. The concentrations in mg/L are estimates. There was no new direct [laboratory sample](../delta_ssc_field_20261230/README.md). At Holland Cut the relation is 10^0.26 times FNU^0.72 using sensor 221. An optical sensor samples a point while the model averages channel 117 by volume. Local grain size, depth, sensor performance, and the regional choice of calibration curve matter. No confidence interval for the conversion at this site was available. We never use a validation site for sediment input.

| 2026 start UTC | Duration | Matched quarters at Holland | Blocks / paired quarters | Largest reading in FNU | Mean proxy / model in mg/L |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oct 18, 08:00 | 336 h | 1,336 | 13 / 1,293 | 9.49 | 1.98 / 3.22 |
| Nov 2, 08:00 | 336 h | 1,338 | 13 / 1,294 | 30.45 | 1.67 / 4.87 |
| Nov 19, 12:00 | 332 h | 1,218 | 11 / 1,095 | 9.21 | 2.42 / 4.92 |

The five-site comparison covers 17,745 observations over 14 supported site-periods. Sensor 27 measures NTU at Rio Vista and Mallard Island. Sensor 221 measures FNU at Holland Cut, Old River at Highway 4 and Turner Cut. Convert each separately. No peak was removed just for being large. That includes the 420.5 NTU at Rio Vista and 309.65 FNU at Turner Cut. Old River has no first-period data and 617 pairs on the second. Neither supports a recent hold. Missing and rejected samples remain absent. Counts in `observations.coverage` include 100 lookback quarters, while `measured` counts after issue only. Historical corrections can change both input and verification data. This is a retrospective study. The other four dates lacked the required sediment forcing.

## Bed experiment

Hold all channels, pools and sediment at the original issue state following a common warmup. Keep water movement fixed. From the next five-minute step allow settling with both sources of erosion, neither, only 117 or only the rest of the network. Suspended material enters the bed when it settles. Each step may return only material that was there before the step. A disabled erosion path retains all its deposits. Two more controls skip both directions of exchange everywhere or on 117 only. The original channel concentration arrays reproduce the earlier hashes on all three dates.

| Root mean square error at Holland Cut, mg/L | Oct 18 | Nov 2 | Nov 19 |
| --- | ---: | ---: | ---: |
| Unchanged (`both`) | 1.795 | 3.770 | 3.121 |
| Settling, no erosion (`neither`) | 1.929 | 1.664 | 2.332 |
| Erosion only on 117 (`local`) | 1.908 | 1.641 | 2.306 |
| Erosion everywhere except 117 (`remote`) | 1.172 | 2.213 | 1.742 |
| No exchange anywhere (`passive`) | 4.408 | 7.696 | 6.399 |
| Skip both processes on 117 (`bypass`) | 1.923 | 3.919 | 3.355 |
| Last optical estimate at issue | 0.556 | 0.823 | 0.506 |

Reducing local erosion while preserving settling helped on all dates. Bypassing local exchange lost all three. With no settling anywhere the inherited and incoming water supplies far too much suspended material. These controls isolate modeled processes. They cannot identify where individual grains were first mobilized.

### Fast fluctuations and phase

In consecutive 100-quarter blocks with at least 90 pairs, subtract each series' matched block mean and sum squared residual differences. Short final pieces and sparser blocks still count toward full-period errors. The centered squared errors, summed over 3,682 quarters in (mg/L)^2, were 2,046.6 for passive transport and 1,188.7 with settling restored. Bringing erosion back added 7,448.9 for a final 8,637.6. Restore 117 first and it adds just 29.5. Restore it last and it adds 1,739.4. Split that interaction equally between the two paths by averaging their marginal effects in each order. That assigns 884.5 to Holland Cut and 6,564.4 to the rest of the network. The 88% in the figure refers only to this added error. It gives no estimate of sediment mass fractions.

The 745-minute component has modeled amplitudes 1.17, 1.47 and 1.69 mg/L versus just 0.09, 0.20 and 0.04 in the proxy. The model lags the proxy by roughly 251, 249 and 159 minutes. Treat these times cautiously. These are paired Fourier projections with no correction for missing quarters. The final observed component barely passes the relative strength check. A lag in a weak optical signal cannot justify moving a flow or sensor clock. The 372.5-minute component has modeled amplitudes 0.17, 0.04 and 0.25 versus 0.08, 0.08 and 0.05 mg/L. The middle comparison fails the amplitude requirement for timing.

In the 3,869 adjacent matched quarter-hour changes, modeled local net exchange alone has RMS 0.185, 0.235 and 0.295 mg/L. The remainder has RMS 0.148, 0.217 and 0.233. For each quarter subtract the sum of the three five-minute net exchanges, each normalized by its contemporaneous volume. The residual includes transport, storage changes and lateral supply. Once material crosses a face its earlier bed history is hidden from this budget. Local jumps can therefore be large even when most of the repeatable pulse depends on other channels. Measured quarter-hour changes have RMS 0.445, 0.691 and 0.403, often *larger* than the model's 0.234, 0.304 and 0.378. Excess movement at tidal frequency can coexist with too little variability over a quarter-hour.

### Which entrance matters?

After seeing the original controls, register a more local test. Leave 117's erosion off, then split the rest of the network into six channels touching 117 directly (`adjacent`) and the rest (`distant`). The two-order calculation gives 1,805.2 and 3,904.3 added squared error respectively. That is a new comparison conditional on 117 retaining deposits. Do not add it to the previous breakdown.

The ends have opposite effects. Omit 115, 116 and 118 at node 99 (`omit_start`), or 120, 121 and 264 at node 102 (`omit_end`). Keep the distant reservoir of mobile sediment active. The node labels indicate the modeled orientation. The water itself can run either way.

| Centered error in mg/L, root mean square | Oct 18 | Nov 2 | Nov 19 |
| --- | ---: | ---: | ---: |
| Both ends active, 117 settling only | 1.033 | 1.549 | 1.484 |
| Omit return at the node 99 group | 1.095 | 1.665 | 1.565 |
| Omit return at the node 102 group | 0.685 | 1.072 | 0.887 |

Omitting return on channels connected to node 102 reduced centered squared error by 56%, 52% and 64%. Omitting the other end increased it by 12%, 15% and 11%. Each switch applies along the entire length of those three channels. The calculation cannot isolate an individual branch or a junction process.

For a final exploratory check, restore the ordinary Holland Cut bed and suppress erosion only in the node 102 group (`omit_end_alone`). Holland Cut's full-period root mean square error fell to 0.956, 1.735 and 1.002 mg/L, reductions of 47%, 54% and 68%. Centered squared error fell by 64%, 63% and 71%. The tidal component was still 247, 231 and 167 minutes late, with amplitudes 0.55, 0.59 and 0.80 mg/L. Even this severe intervention lost to the last reading. Five-site mean absolute error fell to 3.147 mg/L. Rio Vista's mean absolute error increased 1.37% and 2.50% on the first two starts. Old River's root mean square error rose 2.58% on November 2.

Treat the location as a lead. Suppressing erosion indefinitely would trap incoming material on the bed. The next study should separate the three contributions and measure the available material, storage and return paths with local bed and field evidence. These follow-ups were registered after earlier results on the same dates. The agreement across starts is exploratory.

[Earlier water accounting](../../../docs/lab-notebook/entries/holland-storage-return-20261228.json) at junction 102 identified a separate return from Franks Tract accounting for 22.2% to 23.7% of the gross water entering 117 at that end in those replays. That water fraction cannot be assigned to mud. Neither neighbor switch isolates storage openings. A follow-up should separate water and sediment crossing this opening from erosion in the three incident channels.

## Three physical trials

Restore exchange everywhere. Change just the limit on erosion after issue, using the same mechanism throughout the network. In `mosaic` distribute old and settled material across independent patches at 0.14 and 0.11 Pa critical stress. Apply the corresponding fraction of the erosion capacity to each. In `shared` add the two capacities before limiting release to a single stock. The 60/40 weights represent the sample counts at Franks Tract and upper Cache Slough in the [region's cited core study](../../../regions/sf-bay-delta/dsm2.toml). Actual area fractions at Holland Cut are unknown. In `slow` impose a lower bound on the mobilization time using depth H and friction velocity u*. The exposed share of the old stock during each step is 1 minus exp(−0.4 u* Δt / H). The ordinary shear limit still applies. Equating a vertical exchange time to the exposure of sediment on the bottom is speculative.

Average the available periods per gauge, then the five gauges equally. The week split uses the first 672 quarters and all remaining quarters, so the available sites can differ. Apply the [registered rule](plan.md) to paired errors before rounding. A loss counts if either error exceeds the same period's control by over one percent.

| Trial | Holland Cut RMSE by start | Five-site MAE | Five-site RMSE | Holland dates passing all three checks | Site-period losses |
| --- | --- | ---: | ---: | ---: | ---: |
| Original | 1.795 / 3.770 / 3.121 | 3.502 | 6.261 | — | — |
| Independent patches | 1.827 / 3.699 / 3.178 | 3.511 | 6.262 | 1 | 7 |
| Shared stock | 2.071 / 4.105 / 3.309 | 3.552 | 6.251 | 0 | 6 |
| Slower mobilization | 1.717 / 3.642 / 2.998 | 3.467 | 6.239 | 3 | 4 |

Slower mobilization improved both five-site errors in both halves. Yet the mean absolute error at Rio Vista rose 1.62%, 1.73% and 4.92%. At Mallard Island it fell 8.70% on November 2 and rose 6.68% on November 19. Holding Holland's last value still beat every trial. These three replays are correlated development examples. None of the candidates passes the rule and the optical observations alone cannot establish a field improvement.

## Reproducing the result

[Results](results.json) retain errors by period, paired station and intervention, optical support, signed bias, harmonic timing, sediment accounting, source hashes and station controls. [Summary](summary.json) lists equal-site errors and every loss. Only the three physical trials can pass. The percentage change versus a flat block in the detailed results compares the total squared error with that of holding each simulated block mean fixed. It is different from the centered error used to separate processes.

Use Python 3.13, the repository's Sturgeon Python and native environments, NumPy and Pillow. Use only trusted water caches from the [earlier replay](../delta_mud_clock_20261230/README.md). Set W to the original archive with the October 18 and November 2 subdirectories and November 19 at its root. Set OBS to the historical CDEC cache with its web subdirectory. Both inputs are checked against [the original receipts](../delta_mud_clock_20261230/report.json). OUT must be an empty scratch directory. From this directory run

```sh
export PYTHONPATH="$PWD/../delta_mud_clock_20261230:$PYTHONPATH"
python check_mud.py
for date in 10-18 11-02 11-19
do
    python volume.py "$W" "$OUT" "$date"
    python replay.py "$W" "$OUT" "$date"
done
python score_mud.py "$OUT" "$OBS" "$OUT"
python plot_mud.py "$OUT" "$OUT"
cmp results.json "$OUT/results.json"
cmp summary.json "$OUT/summary.json"
```

Never unpickle unknown inputs. The original forcing, water caches and raw station data remain outside this study. The checks include finite nonnegative stocks, conservation, flow reversal, network masks, pairing, phase sign, changes and attribution. The solver rejects negative concentrations. For the complete runs maximum relative sediment imbalance was below 0.000000005 against a limit of 0.0000001.

Repeated the October control, the November 2 slow release and the November 19 node 102 intervention with Holland active using the final scripts. The stored arrays and sediment ledgers matched exactly. Regenerating both score files and the chart also gave identical files.
