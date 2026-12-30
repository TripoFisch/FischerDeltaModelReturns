# Can the missing floodplain be represented by an area curve?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-hypsometry-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Ordering the flood surface by observed wet frequency helps placement while avoiding invented bed elevations.

## Question

Can a measured stage-area relationship distribute the flat survey across a continuous family of shoreline positions?

## Method

Use the same 20 scenes and the same winter splits. On the connected flat platform only, estimate occupied fraction from each training scene using clear QA pixels. Require 65 percent usable within that platform. Use a nondecreasing fit to stage, end-clamped interpolation and no extrapolation in area. Under the repeated-other-winter comparison every target year stays separate. Keep the original surveyed ground and levees outside the unresolvable plateau.

Rank the 10 m platform by earlier frequency of water in its enclosing 30 m footprint with symmetric one-count smoothing and nearer mapped channel at ties. As a distinct control rank by channel distance alone. Invert the stage-area curve at each ranked fraction for an effective activation level. Also test a priority expansion from a mapped core, allowing only shared-face steps and keeping surveyed non-flat thresholds. Force every admitted wet patch to be connected and keep an unconstrained statistical envelope as a placement diagnostic.

Report the same held-sensor, flow-range and fractional scores as before and compare with all preceding controls, including the fitted spatial thresholds. Test sensitivity to plus and minus 12 cm and an alternative stage relation from measured discharge rather than height. A flow-based alternative may change allocation, never assign discharge directly as bed elevation.

## Measured

Require fewer errors than original connected, scalar stage offset and per-cell connected activation in all three winters and forward 2023 matched reflectance. No degradation against the original at high or low flow. Earthwork or a new source remains out of scope.

## Results

Using a stage-to-area curve with wet frequency as a placement rank gave 12.09% pooled error and 12.68% against the alternate optical check. The comparable discharge-driven fit gave 13.68% primary error.

The 2023 stage-frequency result missed 15.16%, against 13.95% for a scalar adjustment. High-flow misses rose from 8.55% to 11.38%. A routed priority variant also failed the transfer requirement.

## Physics

Area placement and physical storage can be separated. Historical wet frequency still incorporates crop patterns and persistent water disconnected from the channel.

## Prediction

This is an annual transfer of shoreline placement using measured stage or flow. No water budget can be inferred from the number of wet samples.

## Decision

Retain the separation of placement and budget. Reject these area curves as an operating rule.

## Limitations

This curve describes visibility conditional on a measured upstream level. It cannot supply volume, exchange, travel time or operational forecasts. Measurements remain spatially correlated.

Repeated dry images and one nearly full window can constrain a curve without resolving off-channel drainage or the unmeasured part of the bypass.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:57:26.277786+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-hypsometry-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-hypsometry-20261230.json)
