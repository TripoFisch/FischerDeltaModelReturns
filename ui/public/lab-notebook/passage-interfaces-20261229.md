# Can the six contacts use the existing Bay and Delta inputs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-interfaces-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

All six new contacts reach wet Bay triangles on all three meshes. Each omitted path carried reversing flow in the archived network.

## Question

Are both ends of each omitted slough reachable from the actual Bay triangles and represented by the existing hydraulic data?

## Method

Carry forward only channels 442, 464 and 528, the three qualified paths in the previous study. Use the original Bay grid first. Retain the full grid and refined shoreline as geometry checks. Rebuild all legacy contacts in their existing order and keep each old edge and crossing. Use the approved prior axis contact one metre into water, rounded as before. Check the actual boundary nodes, wet cross-section, contact depth into the mesh, adjacent triangle, centreline projection fraction and the fraction of hydraulic length retained. Keep the same source and ownership checks.

Inspect only the approved December 2026 archived model arrays ours-t, ours-area, ours-flow_up, ours-flow_down and their metadata. Verify the extract hash, source element identity and lengths. No observations or comparison arrays. Use all eligible times, preserve zero or invalid sections and report their frequency. Keep the exact two signs from the network perspective. A downstream-positive hydraulic discharge enters the upstream end from the Bay and exits to the Bay downstream. For a partial segment use linear interpolation between the two recorded hydraulic ends.

Compute ranges and quantiles of signed discharge, hydraulic velocities and reversal counts. Check the net difference of endpoint discharges against the change in channel storage predicted by reported area and length. Use trapezoidal endpoint flows, remove gaps and report the residual as a fraction of total absolute endpoint flow. Also ask whether the old whole-channel choice had zero modeled flow. This is a consistency check on a named archive, not a measured water budget.

## Measured

Require strict mesh containment of the old and added contact assignments as in the earlier study, and no reassignment of prior crossing faces. Do not assume a tube of constant area where a wet section disappears. Reject any estimate that substitutes a map length for hydraulic chainage or treats missing current data as zero.

## Results

The original layout has 8,429 nodes. The full and shoreline-refined layouts have 53,626 and 13,998. All preserve the 25 earlier contact assignments and add six unique supported openings.

The original grid retained 2,918 m of channel 442, 379 m of 464 and 341 m of 528. The archived endpoint velocities changed sign 24–26 times. All 602 adjacent time intervals had valid area and flow.

The absolute mismatch between integrated endpoint flow and implied storage was 0.212%, 0.386% and 0.0098% of total absolute endpoint flow respectively.

## Physics

The older single-owner classification can hide a branch that the network hydraulics continue to move through. A wet opening at both ends makes a continuous connection physically plausible.

## Prediction

The checks establish support within the model. No independent discharge, salt transport, travel time or biological prediction was measured.

## Decision

Carry these three passages forward as candidates only. Test the current profile and particle movement at both ends before changing ownership.

## Limitations

All three routes were selected with prior geometric knowledge. The archived model tables are development history. Tidal exchange at the actual contacts remains unobserved.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry these three passages forward as candidates only. Test the current profile and particle movement at both ends before changing ownership.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-interfaces-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-interfaces-20261229.json)
