# Can a gauge be scored only where it can constrain water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-isolation-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The strict test declined to score the gauge neighborhood under the largest assumed barrier margin.

## Question

Does the previously measured shoreline gain persist inside a conservative gauge-side footprint under uncertain barrier edges?

## Method

Use the exact mapped gauge location. Compute the reachable area through non-barrier cells using four shared faces and compare a diagonal alternative as a stress case only. Buffer levees and embankments by one and two nominal grid cells. Vary the station by one fine cell in each direction. Do not snap a blocked or off-grid station to wet land. Require all neighboring seeds to land in the same valid component, and check separation from the confirmed Sacramento polygon. Reject an ambiguous layout. Retain optical pixels only where all subcells are stable under the four-face decisions.

Treat the resulting footprint strictly as a diagnostic of attribution. Compare the fixed connected terrain, earlier switch, zero and half-unit contact methods and the open water map within it. Do not refit any arm. Use leave-one-winter-out comparisons before 2020, frozen controls in 2020 to 2022, and the separately seen 2023 images. Record low, moderate and high groups, both optical measures, water detection and ordinary errors, loss of support and exact agreement with the whole-window result before filtering.

Test a synthetic barrier, uncertain station, exterior coordinate, missing boundary, masked grid edge, grid transposition and a rescaled coarse footprint. Domain membership must not depend on target wetness or label support.

## Measured

Keep as a reusable diagnostic only if separation persists without fitting and control conservation checks pass. A shoreline improvement needs both label tests better than the unmodified solver, static map and cutoff on the local footprint, including moderate conditions and the earlier high-flow guard. No operational changes.

## Results

Synthetic divided grids passed scaling and transpose checks. A broken divide, missing barrier, ambiguous neighborhood and invalid coordinates were rejected.

The real station did not have a complete unambiguous neighborhood under every geometry. No substitute point was chosen and no score was emitted.

The later reach diagnostic preserves the reason and all six neighborhood matrices.

## Physics

When the position is uncertain, selecting a nearby connected point can silently switch the hydraulic meaning of a gauge.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain the station veto. Ask separately whether a named mapped reach has stable spatial support.

## Limitations

The outer-window and earlier reference results must remain visible. A local prediction can still fail because the bed, hydrograph, inlets or operations are wrong. The raster window is not a full boundary inventory and finite-width masks do not establish a hydraulic divide.

This test requires a full 10 m position neighborhood even when the reported point itself has a stable location.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:52:37.385183+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-isolation-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-isolation-20261230.json)
