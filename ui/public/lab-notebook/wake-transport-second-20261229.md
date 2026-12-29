# Do the new physical hypotheses work in a second flume run with a different forcing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-second-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The faster record lacks two of the required frames. The planned complete-clock test stopped before comparing velocity.

## Question

Does the ranking of the column and horizontal transport options survive a different experiment?

## Method

Before inspecting velocities, reserve UWA Run21_G0_dt1.0_de0.10_ne5_velocity.nc as the comparison. Apply the same donor, constrained 24-volume, molecular and neutral methods as Run24. Use the file’s own coordinate system, recorded period, depth, forcing, frame interval and viscosity inferred from the Reynolds number. Restrict this test to all common complete columns outside the cylinder and keep image weights at least 0.9 as a sensitivity. Divide observed levels by thickness. Use the first half for initialization and assess the last half. Require a regular clock or keep the failed coverage record. No exclusions based on which experiment wins.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment.

## Results

The registered archive member contains 685 timestamps spanning seconds 0 through 686. The pairs 14 to 16 and 40 to 42 each omit one second.

The exact selected file was 241,699,284 bytes. Its digest and archive receipt are preserved.

## Physics

A model forced at an assumed constant one-second cadence would misplace the pressure acceleration across both gaps.

## Prediction

There is no score under the original regular-clock requirement.

## Decision

Stop the original test. Register a new start after the second gap while keeping the original verification dates.

## Limitations

No synthetic frames were introduced.

The same UWA research group and apparatus collected this separate physical record. A second run is not a second estuary. Keep Run09 untouched. Do not infer density contributions or use measured vertical shear as forcing.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-second-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-second-20261229.json)
