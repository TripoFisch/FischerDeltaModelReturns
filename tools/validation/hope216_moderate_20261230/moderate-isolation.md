# Can a gauge be scored only where it can constrain water?

Registered 2026-12-30T16:52:37.385183+00:00 on the 2.1.5 research tree.

Does the previously measured shoreline gain persist inside a conservative gauge-side footprint under uncertain barrier edges?

Use the exact mapped gauge location. Compute the reachable area through non-barrier cells using four shared faces and compare a diagonal alternative as a stress case only. Buffer levees and embankments by one and two nominal grid cells. Vary the station by one fine cell in each direction. Do not snap a blocked or off-grid station to wet land. Require all neighboring seeds to land in the same valid component, and check separation from the confirmed Sacramento polygon. Reject an ambiguous layout. Retain optical pixels only where all subcells are stable under the four-face decisions.

Treat the resulting footprint strictly as a diagnostic of attribution. Compare the fixed connected terrain, earlier switch, zero and half-unit contact methods and the open water map within it. Do not refit any arm. Use leave-one-winter-out comparisons before 2020, frozen controls in 2020 to 2022, and the separately seen 2023 images. Record low, moderate and high groups, both optical measures, water detection and ordinary errors, loss of support and exact agreement with the whole-window result before filtering.

Test a synthetic barrier, uncertain station, exterior coordinate, missing boundary, masked grid edge, grid transposition and a rescaled coarse footprint. Domain membership must not depend on target wetness or label support.

Keep as a reusable diagnostic only if separation persists without fitting and control conservation checks pass. A shoreline improvement needs both label tests better than the unmodified solver, static map and cutoff on the local footprint, including moderate conditions and the earlier high-flow guard. No operational changes.

The outer-window and earlier reference results must remain visible. A local prediction can still fail because the bed, hydrograph, inlets or operations are wrong. The raster window is not a full boundary inventory and finite-width masks do not establish a hydraulic divide.
