# Couple channel 268 and the two Franks Tract openings

At Franks Tract the same two junctions connect to each other by a channel and to a common reservoir. Moving less water through 268 while preserving all its neighbors forces more water through the reservoir. Does that change which currents carry suspended material to Holland Cut? This study replaces the water supplied to channel and pool transport on an isolated copy and follows sediment through all 553 channels. The 552 other channels are held to their original solutions along with all other pool openings.

![Opening flows and the change in five-site error](opening.png)

## What changed in the hydraulic calculation

The [terrain reconstruction](../delta_franks_219_20261230/README.md) found a connected path around dry ground. Pressure could use a wider wet cross section when we assigned water within the nominal channel to 268 and the adjacent margin to the reservoir. The earlier [partition test](../delta_franks_219_20261230/joint.md) checked whether filling the margin left enough water in the pool. It had not required the original surrounding channel flows to supply the adjusted current at both ends.

Use the same terrain and 100 m and 200 m lateral limits. Reuse the computed pressure, kinetic energy and storage curves at the actual simulated stage. The [input archive checks](../delta_franks_219_20261230/archive.json) verify times and end orientation. The original sediment spin-up remains unchanged. At issue keep the exact channel count and apply only subsequent changes in the surveyed core volume. The existing pool already contains the shelf. Adjust pool storage by the negative difference between the new and old channel storage. This keeps the combined count and avoids inventing a water or sediment pulse.

Flows at both ends are positive from 216 toward 219. Let Q denote net throughflow, S the core volume change per second and w the channel's mean normalized pressure potential. Let a and b be the two archived channel discharges for the interval. Local balance then requires

```text
New flow at 216             = Q + w S
New flow at 219             = Q − (1 − w) S
Extra opening flow at 216   = a − Q − w S
Extra opening flow at 219   = Q − (1 − w) S − b
```

Opening flow is positive into the reservoir. These changes sum to the rate of change of the storage correction in the pool. Keep the original external flows and all five other pool connections. Compare the original archived pressure difference with a local pressure correction.

### Allowing the openings to respond

The transport archive has no opening loss curves. Test a linear long-wave response as an alternative. Estimate the volume flow response per metre of head by Z = W sqrt(g d). Here W is the nominal width of 79.4 m and d is the interval mean archived volume divided by W and the 2,513.3808 m archived length. Use that same scale for both openings. A change in opening discharge ΔP requires a pressure head change ΔP / Z at its connecting node. Keep the original stage for selecting the wetted terrain. Let H be the original head at 216 minus that at 219, C and M the terrain conveyance and inertia. The additional resistance appears on the left in this implicit equation.

```text
M (Q − Q_old) / dt + Q |Q| / C² + 2 Q / Z
    = H + [a + b + (1 − 2 w) S] / Z
```

The force depends on the flow changes at both mouths, so the experiment tends toward the original flows as the response stiffens. This is a consistency test of a local relation. No measured opening coefficient, field velocity or full-network pressure calculation justifies the selected Z. The [sensitivity study](stress.md) varies it independently.

Test the following cases at the same 300 s clock.

- **Fixed stage** uses terrain inertia and storage with the added pressure set to zero.
- **Feedback** solves the local equation with terrain storage and both opening discharges.
- **Old volume** retains the original channel and pool volume histories while solving for a new throughflow with opening feedback.
- **Storage only** retains the original arithmetic mean of the two faces and divides storage changes equally. The channel core and its volume are identical under the two lateral limits.

### Water checks

Require gross flow at each end and each opening to stay within 20% of the archived value and to match direction on at least 90% of active pairs. Check mean stored water and total absolute storage change within 20% on every date. No hydraulic observation is scored here. These ranges cover all three starts.

| Case | Gross flow at 216 | Gross flow at 219 | 216 opening sign agreement | Water gate |
|---|---:|---:|---:|---|
| Fixed stage 100 m | 81.2–83.3% | 83.2–84.9% | 71.8–82.0% | Fail |
| Fixed stage 200 m | 85.7–88.2% | 87.3–89.4% | 78.5–87.8% | Fail |
| Feedback 100 m | 96.1–96.8% | 96.1–96.6% | 94.5–97.4% | Pass |
| Feedback 200 m | 97.0–97.7% | 96.9–97.4% | 95.7–97.8% | Pass |
| Old volume 100 m | 95.9–96.5% | 96.3–96.9% | 94.2–97.3% | Pass |
| Old volume 200 m | 96.8–97.4% | 97.2–97.7% | 95.6–97.7% | Pass |
| Storage only | 100.2–100.3% | 99.7–99.8% | 99.9–100.0% | Pass |

The earlier width screen alone was insufficient. Forcing an opening to take the entire unadjusted difference changes directions too often. The feedback case needs at most about 1.3 cm extra head at either opening. It corrects the area of greatest disagreement. Whether the local timing is correct still requires a measurement.

## Does changing the water carry the right material?

The [three control replays](../delta_holland_paths_20261230/README.md) reproduce the original whole-channel concentration hashes and sediment budgets. Use the same supplied material, initial concentrations, settling, bed inventory and roughness on all variants. Recompute transport and bed exchange under the revised discharges and stored volumes. Retain the original cross-section tables for bed area and wetted perimeter. Any sensor response comes from transport and changing shear. No sensor or bed coefficient is adjusted to fit this comparison.

Use all 17,745 eligible [optical readings](../delta_mud_clock_20261230/README.md) on October 18 and November 2 at 08:00 UTC, each followed for 336 hours, and November 19 at 12:00 UTC for 332 hours, in 2026. The proxy estimates suspended sediment from turbidity. These are historical development replays with revised data. Old River has no October support and sparse November samples. Require lower mean absolute error (MAE), root mean square error (RMSE) and centered squared error at Holland on every start. The centered check uses 3,682 of 3,892 Holland readings, within fixed 25-hour blocks containing at least 90 paired readings. Require lower five-station MAE and RMSE for each week and overall and both errors lower overall at the four other sites. Average available dates within each site before averaging sites. Reject full station-period losses above 1%. Reapply the same rules against the [previous depth-weighted direction test](../delta_franks_channels_20261230/README.md).

Holland's three columns show RMSE, in estimated mg/L like the other columns. Extra digits distinguish the small computational differences. They do not imply sensor precision.

| Method | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Four MAE | Four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Prior direction | 1.79272 | 3.76576 | 3.11498 | 3.501260 | 6.260429 | 3.781958 | 7.102748 |
| Fixed stage 100 m | 1.78939 | 3.76063 | 3.11273 | 3.500313 | 6.259661 | 3.781573 | 7.102681 |
| Fixed stage 200 m | 1.79176 | 3.76297 | 3.11499 | 3.500790 | 6.260197 | 3.781735 | 7.102770 |
| Feedback 100 m | 1.79341 | 3.76721 | 3.11818 | 3.501548 | 6.260826 | 3.781995 | 7.102799 |
| Feedback 200 m | 1.79385 | 3.76800 | 3.11903 | 3.501692 | 6.260977 | 3.782034 | 7.102815 |
| Storage only | 1.79543 | 3.77043 | 3.12089 | 3.502119 | 6.261387 | 3.782153 | 7.102839 |
| Old volume 100 m | 1.79336 | 3.76712 | 3.11805 | 3.501529 | 6.260804 | 3.781989 | 7.102793 |
| Old volume 200 m | 1.79380 | 3.76792 | 3.11890 | 3.501675 | 6.260955 | 3.782029 | 7.102809 |
| Last Holland reading | 0.55636 | 0.82277 | 0.50626 | — | — | — | — |

The two pressure responses pass the original station checks, improving both errors in 12 of 14 available site-periods. Neither matches the earlier plume direction benchmark. Holland still loses by a large margin to holding its last reading. The strongest optical result of these seven trials, 6.259661, fails the direction check at the 216 reservoir opening. No single intervention passes every test. At 100 m, pressure feedback reduces gross delivery to Holland through node 102 by 635, 927 and 824 kg on these three starts. Storage alone increases that delivery and worsens both errors at 13 of 14 available site-periods. Keeping the original volume produces nearly the same gains as the pressure case. The flow redistribution accounts for most of the improvement. See the [combined trial](paired.md).

## Conservation and replication

The first exact closure test caught a discrepancy inherent in the original float32 water. Preserve it as a symmetric correction to the two face flows, at most 0.00012 m³/s per face, leaving the assigned mean throughflow unchanged. This keeps the old channel and pool rounding residuals instead of moving them between the two. Check the added difference before rounding and check each stored value against the propagated float32 bound. Pool volume must remain above its margin water count.

Before rewriting the float32 states the largest added residual was below 8e-9 m³ and the peak node discrepancy below 1.5e-14 m³/s. After rounding, discrepancies were at most 0.063 m³ for the channel, 4 m³ for the pool, 2 m³ for combined storage and 7.7e-6 m³/s at a node. All stayed inside the propagated bounds. The largest relative sediment imbalance was below 4e-9.

[Water results](water.json) report before and after rounding, sign and gross agreement and downstream load into 117, counting repeated crossings. In the [full results](results.json) the existing water field identifies the source archive. The route object records the override actually applied. Compare [base scores](summary.json), [directional reference](previous.json) and [joint gate decisions](gates.json). Positive error changes indicate losses.

From this directory use the verified analysis environment with the matching native extension, W for the original hydraulic archives, LOWER for the prior [branch calculation](../delta_franks_219_20261230/README.md) arrays, CHANNELS for the previous directional experiment, OBS for the CDEC evidence and OUT for a new directory. Use only trusted serialized water.

```sh
export PYTHONPATH="$PWD/../delta_franks_219_20261230:$PWD/../delta_franks_ports_20261230:$PWD/../delta_franks_loop_20261230:$PWD/../delta_franks_channels_20261230:$PWD/../delta_franks_momentum_20261230:$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
mkdir -p "$OUT/control"
python jointwater.py "$W" "$LOWER" "$OUT"
for d in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$d" 7
    python replay268.py "$W" "$LOWER" "$OUT" "$d"
done
python assess268.py "$OUT" "$OBS" "$CHANNELS" "$OUT"
python stress268.py "$W" "$LOWER" "$OUT" "$OUT"
python draw268.py "$W" "$LOWER" "$OUT"
for f in summary.json previous.json results.json water.json gates.json stress.json opening.png
do
    cmp "$f" "$OUT/$f"
done
python check268.py
```
