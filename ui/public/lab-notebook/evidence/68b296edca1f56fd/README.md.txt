# Turner Cut entrance experiment

**Retain the current solver.** Allowing the current to split around the island narrowed the error in discharge but moved the tide in the wrong direction. With the existing roughness and the 0 m terrain cut, median root mean square error fell from 43.23 to 41.49 m³/s. The main tidal component arrived about 89 minutes early, versus 86 minutes early originally. All seven replays had lower average absolute error and worse timing. Most of the reduction was also available from a longer single route.

![Measured reach geometry used for the fork diagnostic and paired timing and discharge results](fork.png)

This is a **linear response calculation** around the frozen Sturgeon water replays. It changes one tidal frequency while keeping the rest of each replay. The experiment measures how a local change could affect the surrounding channels. It does not rerun nonlinear hydraulics or establish issued forecast performance.

## What changed at the island?

The [previous site check](../delta_turner_maps_20261230/README.md) established two mapped routes around an island near the San Joaquin River. We traced both through the [DWR Delta DEM](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d) at 0 and 0.5 m NAVD88. Cross-checks used mapped banks from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Protomaps](https://protomaps.com/). No discharge reading selected a path.

| Water path | Length at 0 / 0.5 m | Median width | Median section area |
| --- | ---: | ---: | ---: |
| Shared approach | 573 / 580 m | 85 / 90 m | 371 / 417 m² |
| East | 884 / 868 m | 60 / 70 m | 143 / 181 m² |
| West | 778 / 766 m | 80 / 100 m | 219 / 264 m² |

- The dry island was identified in the same river-connected terrain as the earlier audit. The raster search starts at node 140, then branches before the island. It requires the two paths to pass on opposite sides. Each step costs its length multiplied by one plus the squared ratio of two cell widths to clearance from dry cells. Diagonal moves cannot cut dry corners. A shared prefix belongs to the approach once. The final traces share only the split cell.
- The east arm ends at node 26. The west ends at the last internal vertex of reach 27 before its display join to node 26. All sampled route cells fell in the independent mapped water. The archived drawing includes line segments joining channel ends to hydraulic nodes. They do not count as another river reach.
- We used centerline lengths simplified to 5 m tolerance. Three sections per piece span the contiguous wetted cells around the trace, at one third, one half and two thirds of its length. Cross-sections use normals to a 120 m local chord. Sampling every 5 m on a 10 m raster does not create finer survey detail. These two levels bound a sensitivity calculation. Neither is a measured tidal stage for all dates.
- Effective moving areas in the primary case are scaled together to preserve modeled volume. Widths are scaled separately to preserve surface area. The required volume multipliers range from 1.40 to 1.51 at 0 m and 1.18 to 1.28 at 0.5 m. The full stored reach is 604–652 m² in mean section. The measured discharge-to-velocity amplitude ratio was 482–502 m². That is only a scale check because reported velocity may come from an index instrument and may also help determine the reported discharge. A separate bound uses unscaled measured geometry for conveyance and holds any remaining water in immobile storage.
- At the existing roughness, the east arm takes about 36–39 percent of the modeled oscillating flow and the west the remainder when outlet levels are equal. No field split measurement was available. A hydraulic control that constricts or closes one arm would change the result.

## What did the gauges show?

Use the seven open starts of August 19, September 3 and 18, October 3 and 18, November 2 and 19, 2026. The first six span 14 days, the final one 332 hours. Keep exact, unflagged 15-minute observations from the [CDEC archive](https://cdec.water.ca.gov/), requiring 75 percent common support. The [earlier receipt table](../delta_turner_maps_20261230/flow.json) records each URL, time and content hash. The unmodified replay reproduces the earlier counts and timing at every supported station.

| Case, 0 m terrain cut | Lead in minutes | Tide amplitude in m³/s | Mean absolute error in m³/s | RMS error in m³/s | Turns matched out of 338 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original replay | 85.81 | 73.22 | 31.75 | 43.23 | 167 |
| One longer route | 88.46 | 66.69 | 30.25 | 41.57 | 170 |
| Two paths, same outlet level | 89.00 | 66.05 | 30.21 | 41.49 | 167 |
| Two paths, two outlet levels | 90.56 | 67.21 | 30.88 | 42.20 | 159 |
| Two paths, fixed endpoint levels | 93.54 | 42.48 | 29.36 | 37.54 | 165 |
| Two paths, alternative drag | 89.48 | 66.91 | 30.69 | 42.00 | 162 |

Medians across starts except the summed turns. Flow errors use 9,293 measured quarters at Turner Cut. The measured tidal amplitude was 50.01 m³/s. Early and late refer to the 745-minute component, with positive delay in the JSON files meaning a later simulation. The change is superimposed on the unaltered frequencies of the original replay for full time series errors. Observed reversals require two supporting quarter-hours on each side. Compare unique turns within 90 minutes using the [original matching rule](../delta_mud_clock_20261230/plan.md). The 0.5 m primary run also missed the timing test, at 88.61 minutes early, 41.57 m³/s RMS error and 169 turns captured.

The [registered rule](plan.md) requires both better timing and smaller complex error on at least five starts for both terrain levels. The nominal fork reduced complex error on all seven starts at both levels but worsened timing each time. In the full set, none of 56 scenario comparisons improved both on even one start. They share the same data and are not 56 independent trials.

The remaining network matters. Its median response impedance magnitude was 5.47 times that of channel 172. Ignoring that feedback at fixed head gives an over-large change in amplitude. At the 0 m primary setting Middle River RMS error increased on all seven starts by a median 0.12 m³/s. Median changes were −0.02 at Old River Highway 4 and about −0.01 at each of Holland Cut and Bacon Island. Mean absolute error rose at the latter two on six starts each. Water-level comparisons use departures from each series mean. The median change in that RMS error at Turner was +0.56 mm. The earlier gauge-clock concern remains unresolved. No time adjustments were made.

## What does the calculation conserve?

The linearized channel law uses a positive flow from start to end, complex oscillations proportional to exp(iωt) and angular frequency ω = 2π / 44,700 s. Write the head per unit flow of a reach of length L, wet section A, hydraulic radius R, Manning roughness n and minor loss K as

```text
Z = 2 mean(abs(Q)) [ n² L / (A² R^(4/3)) + K / (2 g A²) ] + iω L / (g A)
Zfork = Zapproach + 1 / (1/Zeast + 1/Zwest)
```

- The resistance comes from the local slope of the quadratic flow loss. The imaginary part is acceleration. The ratio of original hydraulic radius to its rectangular approximation is retained when calculating the arm radii. Steady equal-head losses set the reference fractions for linearizing friction. The complex arm flows sum to the approach flow. The approach retains its original roughness. The adjacent channels span n = 0.0362 to 0.0373, with the upper value already equal to the original. The added entrance-loss cases use one velocity head per arm. The control with no split uses the common approach plus the section-area-weighted arm length.
- Each channel retains half its modeled surface area at each of its existing terminal nodes. The 553-channel, 463-node calculation holds the prescribed stage perturbation at zero at node 361. It fixes external inflows and keeps side exchanges, pumps, pool and control operations at their replay values. They have no incremental response. Internal channels respond to the changed head gradient. Flow balance at every free node includes the local storage derivative. The maximum residual across the network tests was below 3 × 10⁻¹³ m³/s. This tests the linear correction only.
- At equal outlet level, remove the original series impedance from the network and solve once with a unit discharge perturbation between its two ends. Call the resulting opposing head per flow Zload. Let Q₀ denote the original through-flow harmonic. Keeping all unmodeled forcing fixed gives ΔQ = (Z₀ − Zfork) Q₀ / (Zfork + Zload). The fixed-head control uses Zload = 0. A zero perturbation reproduces the original replay exactly. The baseline need not be a solution of the approximate linear system. Never replace it with an absolute prediction from that system.
- The drag approximation is material. The original tangent law missed the simulated complex head gradient by a median 50.5 percent. In the second approximation, the real part of the ratio of the harmonic of Q|Q| to the harmonic of Q replaces twice mean absolute flow. This reduces median head discrepancy to 15.5 percent. Four to eight channels per period fell back to the tangent law because the harmonic was weak or the drag sign was not supported. Channel 172 never required fallback. The timing conclusion survived. This check is independent of gauge outcomes but still uses modeled flows from the whole replay.
- The separate-outlet sensitivity projects the west terminal onto channel 30. The nearest position is about 565 m along the hydraulic reach and 202 m off the terminal point. That gap limits the interpretation. The test divides channel 30 at the projected fraction, without additional water storage, and couples the two flow perturbations through the common approach. Opening a second port without changing incident pressure makes little difference. Using distinct simulated water levels supplies a 1.24–1.40 mm difference in the oscillating head. The split outlets then push the modeled current still earlier.

## Why stop adjusting local resistance?

The Turner flow component arrived **63–70 minutes earlier than the median error at four surrounding gauges**, comparing paired quarters in each replay. A post-score check asks what a single passive entrance element would need to do to close the full local mismatch. We solved for the two real components of the required perturbation on the common sampling mask. Combining the frozen forcing and network response with that hypothetical change requires negative local resistance on every date with both drag approximations. It would also need an acceleration term about 13–23 times the baseline versus 1.4–2.1 times in the geometric cases. These values were never used to drive a trial.

A purely dissipative entrance cannot do that in this equal-head approximation. This conclusion is conditional on the incoming water, stage and frozen external interactions. It does not prove that two openings are irrelevant or that the measurements are wrong. Before adding a more complex fork, verify the clocks of the discharge and velocity source against a separately timed field series. Then check interior flow partition and phase on the approach to node 142 and the larger Middle River amplitude discrepancy. Measurements on both island arms would distinguish the branch split from a shared upstream error.

## Reproduction

The local reference files and original software are needed for exact replay. Use only the seven trusted local network caches already pinned by the [water study](../delta_mud_clock_20261230/report.json). Never load an untrusted pickle. Use the DWR extract and DEM labeled in [the station map study](../delta_turner_maps_20261230/map.json) and its separate CDEC observation folder. The first six periods are fortnight replays, the last 332 hours. The original source receipts and screening come from that study.

From this directory with the repository Python environment active, set INPUT to the geometry folder, OBS to the prior station-map scratch directory, W to the water collection, SEPT to its September 18 extension, and OUT to an empty scratch directory.

```sh
export PYTHONPATH="../delta_turner_maps_20261230:../delta_mud_clock_20261230:$PYTHONPATH"
mkdir -p "$OUT/finite"
python check_fork.py
python paths.py "$INPUT" "$OBS" "$OUT/paths.json"
cmp paths.json "$OUT/paths.json"
for day in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    python extract.py "$W" "$SEPT" "$OUT" "$day"
done
python score.py "$OUT" "$OBS" "$OUT" tangent
python score.py "$OUT" "$OBS" "$OUT/finite" finite
python ports.py "$OUT" "$OBS" "$OUT"
python feasible.py "$OUT" "$OBS" "$OUT" "$OUT/feasible.json"
python map_fork.py "$INPUT" "$OBS" "$OUT" "$OUT/fork.png"
for file in paths.json cases.json summary.json ports.json finite/cases.json finite/summary.json finite/ports.json feasible.json fork.png
do
    cmp "$file" "$OUT/$file"
done
```

- [Measured sections](paths.json) use NAD83 UTM zone 10N. The 10 m raster and 5 m digitization interval limit precision.
- [Per-period results](cases.json), [station summaries](summary.json) and [separate mouth tests](ports.json) use the tangent law. Compare their [finite-drag per-period results](finite/cases.json), [summaries](finite/summary.json) and [separate mouth tests](finite/ports.json). Each method includes two terrain levels, four roughness and loss combinations plus two controls, and both fixed and responsive boundary conditions. Four additional paired-mouth tests per method give 56 total scenario comparisons. The finite-drag water.flow field in the results stores half the effective drag multiplier.
- [Physical feasibility](feasible.json) is a diagnostic computed after the scores. No feasibility targets were fed back into the trial.
