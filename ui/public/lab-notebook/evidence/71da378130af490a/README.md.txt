# Can the local channel slopes support the original exchange?

The [earlier finite loop](../delta_franks_loop_20261230/README.md) prescribed the simulated discharge into each waterway and solved for the pressure it would need. The 268 entrance required 64 to 92 cm of head compared with roughly half a centimetre from the parent stage gradient. In this test we work in the other direction. Give the network its simulated slopes and let water choose the paths.

## Geometry before currents

Use the same four wet routes at 0 m NAVD88 on the 10 m terrain. A meets the pool, B meets 264, C meets 265, and D meets 268. AB, BC, CA form the loop. DA is the 326 m entrance. A mapped wet cell belongs to its nearest path within the lateral limit, if connected to that route. No cell contributes twice. Retain 40 m as the reference, widen to 100 m, then allow 200 m as a stress test. These last two include some neighboring storage that may never carry the main currents. None of these volumes enters the parent model.

The previous [serial sections](../delta_franks_loop_20261230/geometry.json) treat each approximately 100 m length as a rectangle derived from its volume and surface. Keep that estimate. At 100 m also permit the deeper strips to carry faster water in parallel. Each assigned wet cell contributes 100 square metres divided by the section length to a strip of its own depth. Sum the strip conveyances, width times depth to the five-thirds power divided by Manning roughness 0.0338. Square that sum in the denominator of the section resistance. Add the resistances along the route. Both treatments retain the same mass and inertia.

| Lateral limit | DA water volume | Smallest area | Rectangular discharge for 1 m head | Strip discharge for 1 m head |
|---|---:|---:|---:|---:|
| 40 m | 22,754 m³ | 38 m² | 80 m³/s | 93 m³/s |
| 100 m | 28,995 m³ | 38 m² | 84 m³/s | 99 m³/s |
| 200 m | 34,296 m³ | 38 m² | 86 m³/s | 102 m³/s |

The extra volume hardly changes the narrowest inferred cross section. A [separate terrain test](aperture.md) removes the assignment to a centerline. See the [full sections](sections.json) for the other three passages.

## Hydraulic boundary conditions

Set relative stage zero at the parent junction. Place boundary levels at B, C and D by linearly interpolating each incoming or departing channel from 216 to the opposite end. Use the ratio of AB, CA and DA length respectively to parent channel length. Average the two stage samples bounding each 300 s interval. These are short gradients taken from the original simulation. They are neither independent water-level observations nor full head differences including approach velocity.

Use the same implicit energy loss and inertia as in the previous loop. For one passage, let m be inertia divided by 300 seconds and K be the total resistance. The inverse relation gives the signed flow for a known upstream-minus-downstream level difference.

```text
h = level difference + m Q_old
Q_new = 2h / (m + sqrt(m² + 4K |h|))
```

Start from rest. BC responds to B minus C directly. The other three passage currents depend on A. Use a bracketed scalar solve at A to make AB minus CA minus DA supply the original net input of the pool, external and numerical balance ports. In the free-pool alternative fix A at the parent level instead, retaining both external and balancing flux and letting the pool absorb or supply the residual. No extra water appears in either alternative. This isolated experiment fixes the wet volume. It omits storage from the changing water surface and does not feed currents back into the Delta network.

## What the stages can drive

Compare absolute flow integrated over each run with the corresponding parent value. This counts the back and forth water each time it crosses. The second number is the percentage with the same direction where both magnitudes exceed 1e-8 m³/s. A plausible reproduction of the original exchange requires 80 to 120% gross flow and 90% or better sign agreement at every channel and pool on all three dates. These are internal consistency gates. Even a perfect match would not verify the modeled currents against real currents.

Ranges below span the three dates. Each entry gives gross flow and sign agreement in percent.

| Hydraulic case | 264 | 265 | 268 | Pool |
|---|---:|---:|---:|---:|
| 40 m | 18.6–20.4 / 99.2–99.5 | 35.8–36.5 / 96.4 | 8.1–8.4 / 80.0–81.6 | 100 / 100 |
| 100 m | 21.3–23.4 / 99.6–99.7 | 39.6–40.5 / 96.6–96.7 | 8.1–8.4 / 81.8–82.9 | 100 / 100 |
| 200 m | 21.6–23.7 / 99.5–99.6 | 39.8–40.8 / 96.7 | 8.4–8.6 / 81.9–82.9 | 100 / 100 |
| Parallel strips | 26.5–28.7 / 99.5–99.6 | 45.4–46.7 / 97.6–97.7 | 9.0–9.2 / 82.8–83.8 | 100 / 100 |
| Free pool | 21.1–22.1 / 94.7–95.0 | 39.7–42.1 / 99.2–99.3 | 8.7–9.2 / 96.0–96.2 | 82.8–99.4 / 85.3–89.0 |

No proposed hydraulics pass. The original pool values are imposed in the first four rows. Letting that boundary respond improves the 268 sign agreement but now the pool misses the 90% floor. The deeper paths carry more flow without coming close to the original. In the 100 m case the 95th percentile head shift at A is 2.61 to 2.81 mm. All four flow directions agree in 8,404 of 9,307 possible two-source exchanges.

## Transfer to the observed station checks

Retain the origin of each water supply through one well-mixed volume per passage as in the earlier [tag transport](../delta_franks_loop_20261230/circulation.py). Use a simultaneous backward-Euler balance at junctions and in storage. Keep all initial and external inventories. Source labels belong to the isolated solution. They are not sediment concentrations.

On the original water, use the difference in source shares reaching two simultaneous receivers to select a fraction of an equal-volume donor exchange. Preserve every donor and recipient discharge and use current donor concentrations. Neutralize the preference if any of the four port directions differs between the stage solution and the original network. This protects against treating a modeled inlet as a measured outlet. Repeat the 100 m case without that safeguard for sensitivity. Keep the same pool settlement at every sediment substep. A separate identity treatment sets every preference to zero. No virtual loop volume is added to the Delta solver. These tests cannot demonstrate the sediment effects of actually changing the discharge.

Score all 17,745 previously eligible quarter-hour estimates of suspended sediment from [CDEC turbidity](../delta_mud_clock_20261230/README.md). The October 18 and November 2 starts run 336 hours from 08:00 UTC. November 19 runs 332 hours from 12:00 UTC. These are 2026 development replays using revised inputs. Old River has no October observations and sparse November support. Keep every matched value. Average available starts per site before averaging sites. Centered error uses fixed 25-hour blocks with at least 90 readings. Of Holland's 3,892 pairs, 3,682 qualify for centering.

Require lower mean absolute error (MAE), root mean square error (RMSE) and centered squared error at Holland in all three starts. Require lower five-station MAE and RMSE overall and in both weeks and both averages lower at the other four sites combined. No station-start loss above 1% is acceptable. Repeat against the [earlier depth-weighted approach](../delta_franks_channels_20261230/README.md) and [fixed-flow loop](../delta_franks_loop_20261230/README.md). These standards do not override a failed hydraulic test.

Holland's first three columns show RMSE. All values are estimated mg/L. Additional digits distinguish changes much smaller than measurement uncertainty.

| Routing | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Four MAE | Four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Prior directions | 1.79272 | 3.76576 | 3.11498 | 3.501260 | 6.260429 | 3.781958 | 7.102748 |
| Forced loop | 1.79390 | 3.76776 | 3.11767 | 3.501615 | 6.260866 | 3.782032 | 7.102804 |
| 40 m | 1.79509 | 3.76997 | 3.12035 | 3.502031 | 6.261278 | 3.782122 | 7.102814 |
| 100 m | 1.79526 | 3.77025 | 3.12069 | 3.502082 | 6.261336 | 3.782135 | 7.102821 |
| 200 m | 1.79539 | 3.77049 | 3.12095 | 3.502125 | 6.261382 | 3.782146 | 7.102824 |
| Parallel strips | 1.79518 | 3.77011 | 3.12054 | 3.502057 | 6.261310 | 3.782130 | 7.102819 |
| Free pool | 1.79530 | 3.77031 | 3.12074 | 3.502092 | 6.261351 | 3.782139 | 7.102825 |
| Without guard | 1.79526 | 3.77023 | 3.12068 | 3.502080 | 6.261335 | 3.782135 | 7.102821 |
| Last Holland reading | 0.55636 | 0.82277 | 0.50626 | — | — | — | — |

The 100 m footprint returns 30.24 to 32.54% of the water delivered to 264 from that same channel, but the predicted gross 268 volume falls to 4.35 to 4.79 million cubic metres versus the original 53.29 to 57.30 million. Only the 40 m and parallel strips pass the optical gates against the original. The 40 m pressure experiment moves five-site RMSE from 6.261362 to 6.261278 estimated mg/L. The earlier directional test reached 6.260429. Every pressure alternative loses to that test, the forced loop and holding the last Holland reading. Reject the new split. Check the complete 268 route to 219 and water-level differences on both sides of the mapped throat before inferring new discharge.

## Reproduce the study

Start in this folder in the trusted research environment with the matching native extension and the environment used for the [previous test](../delta_franks_loop_20261230/README.md). Use INPUT for terrain and centerlines, W for the frozen water, ARMS for the earlier island study, OBS for the unchanged CDEC archive, PREVIOUS for the wet-channel comparisons and OUT for a new empty directory. Only load trusted hydraulic files. No protected period is required.

```sh
export PYTHONPATH="$PWD/../delta_franks_loop_20261230:$PWD/../delta_franks_channels_20261230:$PWD/../delta_franks_momentum_20261230:$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python strip_sections.py "$INPUT" "$OUT"
cmp sections.json "$OUT/sections.json"
mkdir -p "$OUT/control"
for d in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$d" 7
    python stage_ports.py "$W" "$ARMS/second-control" "$OUT" "$d" --replay
done
python assess_ports.py "$OUT" "$OBS" "$PREVIOUS" "$OUT"
for name in water.json routing.json results.json summary.json previous.json forced.json
do
    cmp "$name" "$OUT/$name"
done
python check_ports.py
```

The [water ledger](water.json) uses metres, seconds and cubic metres, including the source order 264, 265, 268, pool, other, balance and initial. Inertia denotes the 40 m case, wide the 100 m case, outer 200 m, strips parallel conveyance at 100 m, pool the free pool at 100 m and unguarded the same 100 m currents without requiring sign agreement. The [routing report](routing.json) counts repeated visits. See the [full scores](results.json), [base comparison](summary.json), [previous directions](previous.json) and [forced loop comparison](forced.json). Positive error changes are losses.

The 24 complete sediment runs include three fresh controls and three identity checks. Both reproduced their original predictions. Maximum imbalance was below 1.3e-12 m³/s in the isolated water, 1e-15 relative in the passive tags and 4e-9 relative in sediment. Nine checks include exact pressure, symmetry, reversal, conservation and all station comparisons.
