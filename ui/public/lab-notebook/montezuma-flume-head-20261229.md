# Does the speed past a branch explain more than the speed inside it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-flume-head-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The loss into the flume’s side arm tracked the speed of the oncoming flow much better than the speed in that arm. The data still rule out a single constant across the three runs under the main reduction.

## Question

When a stream turns through 90 degrees, is the head change more consistent with incident speed or the speed of water already diverted?

## Method

Use measured discharges and water levels as inputs. Compare energy and momentum entering the short junction to those leaving it. Test sensitivity to discharge, surface gauge precision and roughness.

## Measured

Equivalent energy differences scaled by approach and branch velocity heads, straight-stream pressure recovery, total power and momentum flux balance, wall-friction sensitivity.

## Results

For inflows traveling 0.421, 0.497 and 0.508 m/s, the estimated drop in energy head to the side arm was 13.74, 16.78 and 15.97 mm. The main water surface rose 1.06, 6.91 and 7.36 mm. Net power lost was positive at 1.53, 2.39 and 3.39 W.

Dividing by the incoming velocity head gave 1.52, 1.33 and 1.21. Dividing by the side-arm head gave 64.92, 13.04 and 6.75. The largest-to-smallest ratios were 1.26 and 9.62 respectively. Subtracting estimated friction at n = 0.009 changed them to 1.28 and 9.76.

The scale advantage survived all 32 shared extreme combinations of outlet flow and level error, all three transverse level reductions and all four friction assumptions. Even independent extremes gave no three-way overlap under the main reduction.

The middle case lost only 0.17 mm of main-stream head. Twelve of the 32 combinations reversed that sign. Estimated wall and bed friction alone can exceed this small difference. The main water rise by itself cannot establish an energy gain.

## Physics

The flow moving past a side mouth matters. Pressure can recover downstream as the main stream slows. Height and bulk current alone do not identify suction at a bend or measure secondary flow. The two tail controls and nonuniform velocities matter.

## Prediction

These are diagnostic balances using the measured split. They cannot count as a prediction of that split.

## Decision

Test closures tied to the approaching and continuing currents with independent control data. Do not assign these inferred coefficients to Delta channels.

## Limitations

Depth-averaged energy flux neglects velocity structure. These calculations use the observed split and cannot verify a predicted share.

## Reproduction

Run python -Bu flume_head.py with flume_one.py and its checked section file. The three sections in the output follow inlet, main and side order. Individual momentum signs follow downstream and outward branch axes.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the energy and momentum check with separate flow and point-gauge perturbations. No coefficient was fit.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-flume-head-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-flume-head-20261229.json)
