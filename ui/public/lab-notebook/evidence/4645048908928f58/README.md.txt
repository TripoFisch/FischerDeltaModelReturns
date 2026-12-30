# Which current can reach channel 264 without a sharp turn?

The [first routing experiment](../delta_franks_routes_20261230/README.md) found a paradox at node 216 on the edge of Franks Tract. Channel 268 has a shorter deep route toward 264, but the model did a little better at Holland Cut when it gave more of this connection to 265. Two rivers can meet almost head on or run nearly in line. To check whether momentum can explain the result, measure approach directions and sections before steering any water.

![Cross sections on the same terrain at two probe placements](sections.png)

**The two panels place 264 on different waterways.** With the nearest probe, the purple sections sit on the channel bending northeast from the three-way meeting. The deeper search puts the same sections across a parallel waterway south of a strip of land. Both placements are near the archived line, which runs along the land. The two angle estimates therefore disagree on which water they describe. The deep test cannot confirm a local connection across the intervening ground.

## Where the approach measurements are reliable

Start from the [10 m terrain and archived channel lines](../delta_turner_maps_20261230/README.md) and the [existing fixed probe locations](../delta_franks_arms_20261230/junction_depth.json). Each channel has two samples, 100 and 200 metres from the junction along its original line. For each sample compare the nearest wet point to a deeper point chosen within half a nominal channel width. Repeat with and without the mapped shoreline, at the 0 m NAVD88 water surface. This compares the location of a section in the terrain. The measurements themselves come from bed elevations, without any observed velocities or currents.

Use the outward line through each arm's original sample pair to set the normal direction of both transects. Starting at each chosen wet point, follow contiguous water on the normal until a bank or one nominal channel width on each side. Integrate depth against distance using 2.5 m increments and nearest 10 m cells. A finer integration step cannot increase survey resolution. Use the two probe coordinates to estimate the current axis only if their separation is at least 20 m and their progression agrees with the arm direction. Otherwise retain the original axis and report the uncertainty.

| Arm | Nearest at 100 m | Nearest at 200 m | Deep at 100 m | Deep at 200 m | Nominal width |
|---|---:|---:|---:|---:|---:|
| 264 | 162 m² | 146 m² | 157 m² | 157 m² | 222 m |
| 265 | 278 m² | 186 m² | 194 m² | 194 m² | 203 m |
| 268 | 561 m² | 44 m² | 575 m² | 102 m² | 79 m |

These areas use the mapped banks. The [section evidence](sections.json) gives the second mask, independent pixel counts, depth and search limits. At 265 the two deep samples fall on the very same point. Counting this twice would imply false precision. The deep 265 test uses its original line.

The inner 268 section reaches the width limit on relatively deep water. Its footprint may include the junction itself. The nearest outer section samples much shallower water over just 57.5 metres. Keeping the same discharge would imply more than a twelvefold increase in speed between these two locations. Test them separately as limiting cases. Do not use either as a replacement hydraulic width.

## A physical steering test

On every transport substep, use the signed solved discharges of 264, 265, 268 and the pool. All ports keep their solved amounts. Consider times with two donors and two receivers. The external inputs and withdrawals retain their ordinary allocations. Let **u** point outward along a channel axis. For a donor i and receiver j, their alignment is the cosine of the turn between the incoming and outgoing directions. The pool has no resolved approach direction, so its projections are zero. More weight goes to incoming water carrying greater momentum per second D, omitting the common density.

```text
C(i,j) = -u(i) · u(j)
D(i) = Q(i)² / A(i)

           D(i) [ C(i,j) - C(i,l) ] - D(k) [ C(k,j) - C(k,l) ]
s = ----------------------------------------------------------------
             [ D(i) + D(k) ] × number of channel receivers
```

The donors are i and k and receivers j and l. Set D to zero for the pool. Positive s favors i going to j and k going to l. Negative s reverses those preferences. The magnitude sets the fraction of the [maximum permissible volume exchange](../delta_franks_routes_20261230/README.md). The row and column totals stay fixed. One receiver's extra sediment is the other's reduction. Uniform concentration gives no change. This is a diagnostic for the effect of incoming momentum on mixing at fixed flow. It cannot predict different total discharges, pressure gradients or travel times.

* **Angle alone** gives every channel donor equal weight and uses original axes.
* **Hydraulic** uses the same directions and the changing area at the beginning of each hydraulic step. Compute area as the volume of the end cell divided by its length.
* **Nearest** and **deep** use each surveyed pair's mean area and supported bearing. **Inner** and **outer** keep the nearest bearing but use just the 100 or 200 m section.
* **Reverse limit** repeats the prior extreme opposite the short connection. **Identity** instruments the substeps with all steering suppressed. Compare this with a separate unaltered control.

### Which arm has the easier turn?

The arms jointly supplied 264 and the pool for 120.1, 120.0 and 118.7 hours respectively. The first two columns show turn angles into 264. Each percentage gives the share of this joint supply time where the model favors 265 over 268. It describes the direction of steering. The percentage of the actual water delivered by each arm is a different quantity.

| Treatment | Turn from 265 | Turn from 268 | Oct 18 | Nov 2 | Nov 19 | Peak implied speed |
|---|---:|---:|---:|---:|---:|---:|
| Angle | 18.6° | 65.9° | 100.0% | 100.0% | 100.0% | 0.26 m/s |
| Hydraulic | 18.6° | 65.9° | 100.0% | 100.0% | 100.0% | 0.26 m/s |
| Nearest | 35.4° | 55.2° | 100.0% | 100.0% | 100.0% | 1.51 m/s |
| Deep | 8.7° | 52.1° | 100.0% | 100.0% | 100.0% | 1.47 m/s |
| Inner | 35.4° | 55.2° | 100.0% | 100.0% | 100.0% | 1.43 m/s |
| Outer | 35.4° | 55.2° | 88.1% | 89.0% | 85.6% | 1.95 m/s |

Peak speed is the largest absolute discharge divided by the associated area across all three arms and dates. The angle-only diagnostic reports hydraulic speed but does not use it. In the model the time-mean hydraulic area occupies 799 to 825 m² on 264, 611 to 635 m² on 265 and 275 to 285 m² on 268. The mean modeled sections include stage variation and channel averaging, so direct equality to a local survey at the reference level is unlikely. Nevertheless the scale of these differences and the very wide inner profile call the location of the active section into question.

The rule with the original hydraulic areas redirects 3.06, 4.81 and 4.94 tonnes away from 264 relative to mixing the same incoming water. At the other end the total gross load entering Holland falls by 0.85, 1.36 and 1.74 tonnes compared with the unmodified control. Some suspended material reaches Holland by different routes.

## Does pool settlement matter?

The earlier test accumulated any redirected pool load for five minutes before adding it to the pool. Here an experiment-local observer intercepts the pool concentration assignment immediately after each substep mass balance. It adds the signed correction divided by that substep's final pool volume. That volume uses the same linear interpolation as the solver. It then clears the pending mass before any new load calculation. Simultaneous external withdrawals keep the ordinary mixed concentration. Later steps see the updated pool. The original transport class is restored after each replay. A count mismatch, inadequate stock or unbalanced transfer fails the test.

The three runs performed 37,304, 37,418 and 40,003 substeps during the scored windows, each 16.7 to 100 seconds long. Every substep had a matching settlement check. Under the reverse limit, 14,511, 14,311 and 15,172 included a nonzero pool exchange. Individual corrections never exceeded 0.00108 percent of pool sediment. Relative to the earlier five-minute calculation, the reverse control raised Holland RMSE by 0.000010, 0.000019 and 0.000018 mg/L. Thus the transfer timing cannot explain the earlier gain on these replays.

## What did the field checks show?

These are retrospective development cases with revised operational and hydraulic inputs. The October 18 and November 2 runs each start at 08:00 UTC and cover 336 hours. November 19 starts at 12:00 UTC and covers 332 hours. All are in 2026. Reuse the [verified CDEC turbidity records](../delta_mud_clock_20261230/README.md) on their quarter-hour clocks and the same station-specific optical conversions. Keep all 17,745 accepted readings, including sparse and high values. Holland contributes 3,892 and its short-period comparison uses 3,682 in 25-hour blocks of at least 90 valid readings. Old River has no October observations and few on the second start. These are indirect estimates of sediment concentration.

Require lower Holland mean absolute error (MAE), root mean square error (RMSE) and centered squared error on every date. Both averages across five stations must fall overall and in each week, and both must fall across the other four stations overall. Average available dates before averaging stations. Any increase exceeding one percent on a full station period vetoes a pass. Detailed digits distinguish small numerical changes that may be too small to verify in the water.

The first three columns below give Holland RMSE. All errors are in estimated mg/L.

| Treatment | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Four MAE | Four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Control | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Identity | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Reverse limit | 1.78844 | 3.75843 | 3.10596 | 3.499883 | 6.258926 | 3.781603 | 7.102587 |
| Angle | 1.79357 | 3.76733 | 3.11709 | 3.501546 | 6.260751 | 3.782013 | 7.102774 |
| Hydraulic | 1.79282 | 3.76593 | 3.11519 | 3.501293 | 6.260468 | 3.781970 | 7.102757 |
| Nearest | 1.79191 | 3.76424 | 3.11311 | 3.500967 | 6.260154 | 3.781899 | 7.102754 |
| Deep | 1.79058 | 3.76193 | 3.11029 | 3.500535 | 6.259699 | 3.781799 | 7.102724 |
| Inner | 1.79140 | 3.76336 | 3.11203 | 3.500799 | 6.259981 | 3.781860 | 7.102744 |
| Outer | 1.79521 | 3.77010 | 3.12028 | 3.502071 | 6.261294 | 3.782152 | 7.102818 |
| Latest reading | 0.55636 | 0.82277 | 0.50626 | — | — | — | — |

**Five of the six geometry-based cases passed.** All six improved full and centered errors at Holland on every date. All improved both five-site scores overall and in each week. Using only the outer section increased the four-site average MAE outside Holland by 0.000006 mg/L and failed the transfer test. That small failure matters because it occurs precisely where the inferred active cross section is least certain.

The hydraulic case improved both errors in 12 of the 14 available station periods. Its largest increase was 0.001 percent in Old River RMSE on November 2. Its five-site RMSE gain was about 0.014 percent. The reverse limit passed again. Holding Holland's last optical estimate remains much more accurate.

**Decision.** Keep all defaults. Resolve the two parallel waterways on 264 before interpreting a line as a physical connection. The smaller turn from 265 supports the previously counterintuitive plume direction, but the true active cross section and the amount of plume separation remain uncertain. Test the portable hydraulic rule at another split with simultaneous discharge measurements. Resolve the cross section of 268 outside shared water and sample both approaches at the same stage before using a local area correction.

## Replication

Use the study environment with the current native extension. Start in this directory with INPUT pointing to the trusted original terrain and model geometry, W to the trusted water archive, OBS to the CDEC observation cache and OUT to a new empty directory. Load only verified water archives. Compare the surveyed profile file first. The simulation reads the checked copy.

```sh
export PYTHONPATH="$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python profile216.py "$INPUT" "$OUT"
cmp sections.json "$OUT/sections.json"
python draw216.py "$INPUT" "$OUT"
mkdir -p "$OUT/control"
for day in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$day" 7
    python momentum216.py "$W" "$OUT" "$day"
done
python score216.py "$OUT" "$OBS" "$OUT"
for name in sections.png routing.json results.json summary.json
do
    cmp "$name" "$OUT/$name"
done
python check_momentum.py
```

The [routing summary](routing.json) lists all arm quantities in the order 264, 265, 268. The two turn angles toward 264 are for donors 265 and 268. The [score summary](summary.json) records positive changes as losses. The [detailed record](results.json) carries both node ledgers, station-level observations and mass checks. The reported local changes toward 264 compare a steered transfer with mixed donor water on that step. Gross changes toward Holland compare complete replays and include repeated tidal visits.

All three controls reproduced the original channel hashes and mass ledgers. The three instrumented no-transfer runs also reproduced these and all scores exactly. Peak relative global sediment imbalance across the 27 runs was below 4 × 10⁻⁹. The largest absolute pool settlement rounding discrepancy was below 4.3 × 10⁻⁸ g. All eight targeted checks passed. The four JSON evidence files and map regenerated identically.
