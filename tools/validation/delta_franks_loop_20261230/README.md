# The southern bypass stores water through a tidal reversal

The [wet route map](../delta_franks_channels_20261230/README.md) showed that two connections drawn at one point actually run around dry ground. In a one-point calculation, water entering from one arm cannot leave through that same arm until a later visit. Giving each of the two passages a finite length and volume permits water to turn back while still inside the local loop. Test that mechanism separately from any sediment calibration.

![The four passages and the simulated first day of bypass currents](loop.png)

## One volume for each patch of water

A is the northern meeting near the pool and channel 268. B is the northeast connection toward 264 and C the southwest one toward 265. Trace the earlier 1 m wet paths around both ends of the strip. Put B and C at their furthest positions along the archived axis of 264. Choose A on the perimeter nearest the depth-weighted three-arm meeting. The first attempt to join A to the earlier 268 line found a gap of more than one grid step. Resolve it with the shortest continuous path through at least 1 m depth. Together with the first 300 m of the earlier route this gives the finite 268 entrance from D. Check each diagonal step against both wet corners.

Use the [DWR terrain and mapped water](../delta_turner_maps_20261230/README.md) at 0 m NAVD88. Give each wet 10 m cell to its nearest path sample, breaking ties in the order AB, BC, CA, DA. Retain only connected patches that touch their own route. Use a lateral cap of 40 m, about half the narrowest archived channel width. Repeat at 20 m. Divide each path into sections about 100 m long. For each take the volume over length as the cross-sectional area and the wet surface over length as width. Use a rectangular hydraulic radius from these dimensions. No cell contributes to two paths. This is an isolated diagnostic footprint. The full Delta run retains all of its existing volume and bed.

| Passage | Length | Volume at 40 m cap | Volume at 20 m cap | Smallest section at 40 m cap |
|---|---:|---:|---:|---:|
| A to B | 446 m | 61,117 m³ | 41,733 m³ | 116 m² |
| B to C, southern bypass | 943 m | 111,456 m³ | 80,903 m³ | 82 m² |
| C to A | 524 m | 85,326 m³ | 51,003 m³ | 128 m² |
| D to A, entrance | 326 m | 22,754 m³ | 15,902 m³ | 38 m² |

The wider assignment contains approximately 281,000 m³. The topology follows the measured wet mask, but the division between junction and channel storage is uncertain. The [section ledger](geometry.json) records the effective area and resistance of each passage. Membership at zero does not model tidal expansion over a bank.

## How much can flow around the loop?

Use the original [five-minute node 216 transactions](../delta_franks_arms_20261230/README.md). Supply the observed-in-model discharges from 264 at B, 265 at C, 268 at D and the pool and external sources at A. These values are simulated. Preserve all supplies and withdrawals, including any simultaneous external transactions. The original five-minute records show a small difference between total inflow and outflow. Keep it in an explicit balance port at A. Its largest flow is less than 0.000025 m³/s.

Positive flow runs A to B, B to C, C to A and D to A. Denote the signed inflows by F. Local continuity leaves just one unknown x.

```text
Q_AB = x
Q_BC = x + F_264
Q_CA = x + F_264 + F_265
Q_DA = F_268
```

Sum the inertia and friction contributions of every section of length L, hydraulic radius R and area A in a passage. Use the shared archive Manning roughness 0.0338.

```text
M = sum L / (g A)
K = sum L n² / (A² R^(4/3))
head = M (Q_new - Q_old) / dt + K Q_new |Q_new|
```

Solve for zero summed head around AB, BC and CA with implicit quadratic resistance. Start from equilibrium, then retain the preceding flow between the 300-second intervals. Compare with equilibrium every step and with BC closed to through flow. The entrance discharge is imposed, so its head is a diagnostic consequence and cannot control the ring current here. This distinction makes an independent pressure check important.

Local flow closes within 4e-14 cubic metres per second. The bypass carries 30 to 31 million cubic metres toward 265 and 26 to 29.4 million back in each replay. Inertia reverses the equilibrium direction in BC for 125 to 145 minutes over each replay. Peak speed there reaches 0.99 to 1.10 m/s.

## Where did the water entering 264 come from?

Carry a separate conservative label for each of the three channels, the pool, external input, balancing water and initial inventory. The labels record the most recent entry into this isolated system. They cannot establish the original source of a parcel in the Delta. Use one fully mixed water volume per path. At each interval solve the upwind tag balances at all junctions and in all finite cells together by backward Euler. Retain the inventory in a closed branch. Compare four equal-volume subdivisions per path, an instantaneous limit with zero mobile residence, the narrower footprint, closed BC and steady momentum.

The table reports the fraction of gross delivery toward 264 that originally entered from 264 itself, including multiple tide cycles. In the instantaneous test this return is impossible because one channel end cannot draw and supply at the same instant.

| Treatment | Oct 18 | Nov 2 | Nov 19 |
|---|---:|---:|---:|
| Instantaneous | 0.00% | 0.00% | 0.00% |
| Inertia with storage | 7.66% | 7.73% | 6.90% |
| Equilibrium with storage | 7.53% | 7.60% | 6.78% |
| Closed bypass | 3.70% | 3.73% | 3.34% |
| Narrower footprint | 4.67% | 4.72% | 4.22% |
| Four cells per path | 7.26% | 7.35% | 6.57% |

The bypass more than doubles the return share in the one-cell calculation. Narrowing the assigned footprint has a larger effect than removing inertia. Four cells keep most of the effect. These comparisons test changes in idealized residence and numerical mixing. They do not show that a measured returning parcel carried the same fraction of suspended sediment.

## Could the parent solution drive those discharges?

Mass balances close, but pushing the original discharge through the shallow 268 section requires a head difference of 64 to 92 cm at the 95th percentile. A linear share of the parent channel gradient gives only about half a centimetre. Compare absolute head at the 95th percentile with the absolute end-stage difference scaled by route length over channel length. AB needs 15 to 19 cm versus 0.43 to 0.45 cm. CA needs 3.1 to 4.2 cm versus 0.77 to 0.80 cm. A linear gradient can miss a local constriction. These simulated gradients still provide no support for forcing all the water through this narrow footprint.

## A separate test against the optical records

Changing the full solver to store the isolated volume as well as its existing channel volumes would double count water. Instead use the tag results only to test which current should favor each outlet in an ordinary mixing step. For donors i and k and receivers j and l let Y(j,i) be the water fraction at j labeled i. Define an exchange preference

```text
w = ((Y(j,i) - Y(j,k)) - (Y(l,i) - Y(l,k))) / 2
```

A common mixture gives zero. Perfectly separated donor streams give a magnitude of one. Apply this fraction of the [largest permissible exchange](../delta_franks_routes_20261230/README.md) in the indicated direction. Do not change a single hydraulic discharge. Use contemporaneous donor concentrations, giving equal and opposite changes in sediment received. Handle the balancing pool load at every [transport substep](../delta_franks_momentum_20261230/README.md). The model uses current interval routing. The projected sediment never waits in a second volume. The projection consequently tests an effect of residence on relative routing, not a delayed sediment pulse. The tags come from a full five-minute interval and cannot be treated as real-time substep forecasts.

Score all 17,745 paired [CDEC optical estimates](../delta_mud_clock_20261230/README.md). The October 18 and November 2 starts cover 336 hours from 08:00 UTC. November 19 covers 332 hours from 12:00 UTC, all in 2026. Preserve sparse and high readings. Old River has no October data and limited data in the second period. Holland Cut contributes 3,892 readings. Of those, 3,682 support the centered comparison within fixed 25-hour blocks holding at least 90 readings.

Require lower mean absolute error (MAE), root mean square error (RMSE) and centered squared error at Holland on all three starts. Require both errors to fall across five gauges overall and within each week and across the other four gauges overall. Average available starts within a site first. Reject any full site-period loss over one percent. Reapply the tests against the [earlier depth-weighted 100 m approach](../delta_franks_channels_20261230/README.md). These are development replays on revised inputs. Turbidity is a proxy for sediment and cannot verify local flow paths.

The first three columns show Holland RMSE. All errors are in estimated mg/L. Extra digits distinguish very small differences in these calculations.

| Routing | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Four MAE | Four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Prior | 1.79272 | 3.76576 | 3.11498 | 3.501260 | 6.260429 | 3.781958 | 7.102748 |
| Identity | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Inertia | 1.79390 | 3.76776 | 3.11767 | 3.501615 | 6.260866 | 3.782032 | 7.102804 |
| Steady | 1.79391 | 3.76777 | 3.11768 | 3.501616 | 6.260867 | 3.782032 | 7.102804 |
| Closed | 1.79533 | 3.77028 | 3.12068 | 3.502087 | 6.261352 | 3.782143 | 7.102833 |
| Narrow | 1.79356 | 3.76717 | 3.11695 | 3.501507 | 6.260747 | 3.782007 | 7.102794 |
| Four-cells | 1.79385 | 3.76766 | 3.11759 | 3.501598 | 6.260851 | 3.782028 | 7.102805 |
| Instant | 1.79405 | 3.76806 | 3.11794 | 3.501673 | 6.260910 | 3.782048 | 7.102800 |
| Latest reading | 0.55636 | 0.82277 | 0.50626 | — | — | — | — |

All open variants clear the original scoring screen. None clears it against the earlier depth-weighted directions. The pressure discrepancy rules out adopting the split. The five-site average RMSE moves from 6.26136 to 6.26087 estimated mg/L. The earlier depth-based routing reaches 6.26043. Every treatment still loses at Holland to holding the last reading. Keep the existing solver. First resolve the channel cross sections and drive the isolated loop with boundary water levels so that each discharge can respond to the losses.


## Replication

Start in this directory with the trusted analysis environment and current native extension. INPUT contains the original model line work and terrain. W contains the archived hydraulic solutions, OBS the CDEC evidence, ARMS the previous island results and PREVIOUS the previous wet-channel results. Use only trusted serialized inputs. OUT is a new empty folder. Regenerate and compare the profile first because the calculations read the checked copy.

```sh
export PYTHONPATH="$PWD/../delta_franks_channels_20261230:$PWD/../delta_franks_momentum_20261230:$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python perimeter.py "$INPUT" "$OUT"
cmp geometry.json "$OUT/geometry.json"
mkdir -p "$OUT/control"
for d in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$d" 7
    python circulation.py "$ARMS/second-control" "$OUT" "$d"
    python project216.py "$W" "$OUT" "$d"
done
python pressure.py "$W" "$OUT" "$OUT"
python draw_loop.py "$INPUT" "$OUT" "$OUT"
python assess_loop.py "$OUT" "$OBS" "$PREVIOUS" "$OUT"
for name in water.json loop.png routing.json results.json summary.json previous.json
do
    cmp "$name" "$OUT/$name"
done
python check_loop.py
```

[Water, pressure and label balances](water.json) use cubic metres, seconds and metres. Tag order is 264, 265, 268, pool, external, balance and initial. The rows of delivered quantities follow the same order without initial. The [routing summary](routing.json) distinguishes local transfers toward 264 from changes in gross delivery toward Holland Cut. Those count repeated tidal visits. The [station results](results.json), [base comparison](summary.json) and [comparison with the earlier routing](previous.json) retain each period. Positive changes mean larger errors.

Nine checks cover the loop and its controls. A second run from the saved water and sediment replays reproduced the geometry, circulation, pressure audit, map, routing and score files byte for byte. The full sediment solver ran 24 times, including the fresh base and identity controls. Both controls reproduced the original predictions. The largest relative sediment imbalance was below 4e-9.
