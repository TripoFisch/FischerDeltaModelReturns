# Do distinct incoming plumes matter at junction 216?

The [previous island study](../delta_franks_arms_20261230/README.md) placed the archived junction on dry ground. Two nearby deep channels, 265 and 268, appear to meet by a much shorter route than the one connecting 264. The two supply 95 to 96 percent of sediment entering 264 from this end of the network. This study asks how much suspended sediment could change its destination if the nearby channels carried plumes past one another before they fully mixed. The water simulation stays fixed.

## Do the inferred routes depend on which water the probes pick up?

Reuse the [10 m terrain, mapped banks and archive lines](../delta_turner_maps_20261230/README.md) and [original probes](../delta_franks_arms_20261230/junction_depth.json). Find the shortest route between each pair of arms through connected water within 1 km. For diagonal steps both common corners must also be wet. At the zero NAVD88 surface test any wet ground, at least 1 m of depth and at least 1.5 m. Keep the same endpoints even when a threshold excludes them. Repeat with and without mapped banks and with nearest and deep locations at the two along-channel distances.

| Probe position | Depth | 264 to 265 | 264 to 268 | 265 to 268 |
|---|---:|---:|---:|---:|
| Nearest at 100 m | Any wet depth | 233 m | 161 m | 84 m |
| Deep at 100 m | Any wet depth | 803 m | 629 m | 191 m |
| Deep at 100 m | 1 m or deeper | 857 m | 677 m | 191 m |
| Deep at 100 m | 1.5 m or deeper | 899 m | 714 m | 191 m |
| Deep at 200 m | 1 m or deeper | 818 m | 690 m | 187 m |

These rows use the mapped banks. The [complete route comparison](detours.json) shows a consistent ordering. Every resolved trio connects 264 to 268 by a shorter path than 264 to 265. The intermediate detour fraction used below ranges from 43 to 58 percent across deep probes. With the nearest probes it falls to 10 to 11 percent, and those probes cannot support the deeper tests. A shallower probe might represent a different waterway. Length alone cannot establish current direction or which cross section belongs on an arm.

## A conservative limit on plume separation

At any instant three channel ends and one opening to the pool form four water ports. Two distinct inputs and two distinct outputs are required for a change in routing at fixed discharge. If only one receiver is drawing, all donors already give their full available share to it. If only one donor supplies the junction, its water has one concentration.

For simultaneous donors i, k and receivers j, l start from the fully mixed flow between each pair. Use positive flow magnitudes. The denominator includes external supplies. Compute a volume exchange rate z.

```text
M(i,j) = source(i) × demand(j) / total supply
-min(M(i,j), M(k,l)) <= z <= min(M(i,l), M(k,j))
```

Add z to the flows i to j and k to l and subtract it from the other two. Each donor and receiver retains exactly its old discharge. The load rate to j changes by z times the concentration difference between i and k. The opposite change goes to l. Each affected transfer must remain nonnegative. Delivery uses the same face concentrations as the channel transport and the current pool concentration. Only the receivers change. At each exchange, outside sources and withdrawals keep their original share. Later concentrations can change when this water returns.

The physical hypothesis pairs 265 with 268 and the pool with 264 in both directions. Maximize these pairings where they can be made, leave the unresolved cases mixed and test the opposite choice. In the intermediate case, use 55.5% of this maximum exchange. This fraction equals one minus the directness of 264 to 265 divided by the directness of 265 to 268 at the earlier 100 m deep probes and the 1 m threshold. Directness is chord divided by wet path length. It provides a sensitivity scale, without identifying any real mixing coefficient.

For two more extreme tests, always send 264 as much of the clearer or muddier input as possible when it draws. This deliberately uses model concentrations at each transport step. The limits apply to the available water at that instant. The water carries its new loads into following steps so the extremes need not bound the total change after many tides. Neither extreme is a proposed physical rule.

As the model uses the same outgoing node concentration for the pool and any external exports, do not separate a pool delivery on a step with a simultaneous external export. Report the omitted opportunities separately. A [second calculation](limits.json) uses the original five-minute ledger and average donor concentrations. It also permits a distinct pool concentration on those omitted steps. This fixed-state calculation measures changes before downstream transport, bed reactions and return flow.

## How much could move?

The first five treatments could exchange the sources of only 2.1 to 2.6 percent of water entering 264 while protecting exports. Where both incoming and outgoing pairs were present, the upstream route pairing of 265 and 268 was active for about 12 to 13 hours of each two-week period. It sent an additional 372, 557 and 436 kg toward 264 relative to fully mixing those same incoming concentrations. Its effect on Holland's estimates never exceeded 0.00075 mg/L.

The offline check exposed a much larger opportunity. The main case by volume involves **265 and 268 supplying both 264 and the pool at once**. With both neighbors running the same way, the original rule leaves them mixed. The first five cases also leave pool deliveries mixed if even a small external withdrawal is present. The calculation below leaves the withdrawal's concentration alone but allows the pool to receive a different concentration. It uses five-minute mean inlet concentrations from the original control and expresses changes toward 264 in tonnes.

| Start | Original toward 264 | Water eligible before | Eligible after | Clearest changes | Muddiest changes |
|---|---:|---:|---:|---:|---:|
| Oct 18 | 243.5 t | 2.15% | 91.30% | −8.22 t | +4.95 t |
| Nov 2 | 354.3 t | 2.44% | 91.75% | −12.93 t | +7.78 t |
| Nov 19 | 375.7 t | 2.58% | 90.61% | −13.41 t | +8.09 t |

Eligible water counts all simultaneous two-source, two-destination periods, including cases where the particular tested pairing would make no change. Only a fraction can trade places. Keeping the original 265 to 268 preference gives the same local limits even after lifting the export restriction.

### A second pair of runs

The [follow-up protocol](plan.md) applied this finding to the transport model before inspecting any new score. Favor direct movement between 268 and 264 and between 265 and the pool. In the second test, reverse the assignments at the same opportunities. Sum the equal and opposite load for the pool separately at every transport substep and settle it once after the five-minute hydraulic interval. Channel changes still apply at every substep. The simultaneous external withdrawal still uses the ordinary mixed concentration. This timing approximates feedback through the pool. Check the before and after masses and measure the largest correction relative to existing pool mass.

Where 265 and 268 jointly feed 264 and the pool, the short route gives priority to 268 toward 264. The reverse gives priority to 265. If the tide turns, recompute which assignments are possible. These limits affect other flow directions too. The reverse rule is a counterexample to prioritizing the short connection, without establishing a physical preference for the longer branch.

| Local change relative to mixing the same incoming water | Oct 18 | Nov 2 | Nov 19 |
|---|---:|---:|---:|
| Short preference toward 264 | +3.37 t | +5.25 t | +5.71 t |
| Reverse preference toward 264 | −7.40 t | −11.57 t | −12.51 t |
| Short preference toward the pool | −3.84 t | −5.97 t | −6.25 t |
| Reverse preference toward the pool | +7.83 t | +12.24 t | +13.01 t |

The other two arms receive the balancing amounts. The largest end-of-step correction was 0.0107 percent of pool mass. In the reverse case median absolute changes in estimated Holland concentration were 0.0037, 0.0059 and 0.0089 mg/L. The largest change across all five sites was 0.067 mg/L.

### What reached the far end of 264?

At [junction 102](../delta_holland_paths_20261230/README.md), sum the contributions to channel 117 over the full period. The table shows gross suspended transfers into Holland Cut. Tides may carry the same sediment through the junction several times.

| Transfer at 102 | Oct 18 | Nov 2 | Nov 19 |
|---|---:|---:|---:|
| Original total toward Holland | 1,035.50 t | 1,507.04 t | 1,806.01 t |
| Change with the shorter preference | +1.02 t | +1.63 t | +2.03 t |
| Change with reversed preference | −2.25 t | −3.61 t | −4.60 t |
| Change from 264 alone with reversed preference | −3.49 t | −5.60 t | −7.15 t |
| Change from the pool with reversed preference | +0.93 t | +1.53 t | +1.85 t |
| Change from 121 with reversed preference | +0.33 t | +0.48 t | +0.72 t |

The reduction along 264 is partially offset by increased gross delivery through the pool and eastern channel 121. This explains why moving even ten tonnes near junction 216 can have a small effect at Holland. Retrieve these numbers from each run's full node ledger by differencing the `to117_kg` fields against the control and dividing by 1,000.

## Did a change reach the field stations?

All tests keep the [same calibrated optical data](../delta_mud_clock_20261230/README.md). These are retrospective estimates of suspended sediment from five CDEC turbidity instruments. All 17,745 paired readings remain, including sparse and extreme values. The cut contributes 3,892 readings and 3,682 in fixed 25-hour blocks with at least 90 valid samples. Old River contributes no October readings and has limited coverage in the first November replay. The three development runs start in 2026 on October 18 and November 2 at 08:00 UTC for 336 hours and on November 19 at 12:00 UTC for 332 hours. The hydraulic inputs include later revisions.

For each date require lower mean absolute error (MAE), root mean square error (RMSE) and centered squared error at Holland. Test MAE and RMSE equally across the five stations for both weeks and the entire period, averaging a station's available starts first. Repeat the full-period comparison without Holland. Reject any site and period where either error rises more than one percent. The first three columns below are Holland RMSE. All seven columns use estimated mg/L. Extra digits distinguish tiny computational changes. They do not represent instrument precision.

| Routing | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Four MAE | Four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fully mixed | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Partial | 1.79547 | 3.77051 | 3.12085 | 3.502128 | 6.261386 | 3.782152 | 7.102829 |
| 265 to 268 | 1.79556 | 3.77064 | 3.12096 | 3.502152 | 6.261405 | 3.782158 | 7.102827 |
| Opposite | 1.79514 | 3.77002 | 3.12048 | 3.502037 | 6.261314 | 3.782133 | 7.102839 |
| Clearest | 1.79514 | 3.77002 | 3.12045 | 3.502035 | 6.261312 | 3.782132 | 7.102838 |
| Muddiest | 1.79556 | 3.77064 | 3.12098 | 3.502155 | 6.261407 | 3.782159 | 7.102827 |
| Prefer 268 toward 264 | 1.79853 | 3.77574 | 3.12722 | 3.503077 | 6.262453 | 3.782382 | 7.102942 |
| Reverse that preference | 1.78843 | 3.75841 | 3.10595 | 3.499879 | 6.258923 | 3.781602 | 7.102587 |
| Latest reading | 0.55636 | 0.82277 | 0.50626 | — | — | — | — |

**Only the reverse of the short-route preference passed the score tests.** It lowered both errors in 12 of 14 station periods. Its largest error increase was 0.0026 percent in mean absolute error at Mallard Island on November 2. Holland RMSE fell by 0.32 to 0.47 percent across the three dates, while the mean across the five sites fell by just 0.039 percent. The opposite and clearest treatments in the first group met the Holland and five-site guards but raised RMSE at the other four combined. The latest reading remains far better at Holland.

**Decision.** Keep the original settings. The numerical benefit came from steering against the shorter surveyed connection. A different direction may be plausible if the longer arm has higher momentum or a straighter entry, or the probe lies on another branch. The optical data cannot identify which. Next measure cross sections and approach angles on both waterways. Test a rule derived from incoming momentum, revisit the separate pool load at each transport substep and compare independent current directions before considering a change.

## How to repeat the test

Start in this directory with the trusted research environment and current native extension. Use INPUT for the original terrain and geometry archives, W for the trusted water cache, OBS for the CDEC evidence cache, OLDOUT for the previous [island test outputs](../delta_franks_arms_20261230/README.md) and OUT for an empty working directory. Load only verified, trusted serialized water caches.

```sh
export PYTHONPATH="$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python detours.py "$INPUT" "$OUT"
python limits.py "$OLDOUT/second-control" "$OUT"
mkdir -p "$OUT/control"
for day in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$day" 7
    python transfer216.py "$W" "$OUT" "$day"
done
python compare216.py "$OUT" "$OBS" "$OUT"
for name in detours.json limits.json results.json summary.json
do
    cmp "$name" "$OUT/$name"
done
python check_routes.py
```

[Full results](results.json) include every five-station comparison and the junction ledgers. Positive deltas in the route logs mean additional sediment received in the order 264, 265, 268 and pool. These are relative to complete mixing with the same donor concentrations in that run. The accumulated gross exchange counts one side of each swap. It counts every tidal visit. The [score summary](summary.json) gives paired changes in percent, with positive scores indicating greater error.

The three controls matched their archived channel hashes, mass ledgers and scores. Across 24 runs the largest relative sediment discrepancy was under four parts per billion. Local exchange rate residuals stayed below 1.5 × 10⁻¹³ g/s before pool settlement. Eight targeted checks cover every direction, nonnegative allocations, load conservation, unresolved cases, exports, terrain and five-gauge evidence. The four generated JSON files reproduced byte for byte.
