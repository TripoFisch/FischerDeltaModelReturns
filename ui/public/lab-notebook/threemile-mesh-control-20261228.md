# Is the transport bridge integrating virtual sections consistently?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-mesh-control-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The solver can move the intermediate sections without adding water.

## Question

A moving midpoint changes how a transport cell sees the interior level and volume. Are the initial water and concentration unchanged?

## Method

Audit section weights, initialization and the exported transport volumes on each test mesh with the original expanded model. Inspect whether apparent extra tracer resolution comes from new measured data. Prefer an identical-inventory identity test. Quantify any original mismatch and replay an exact disabled case before interpreting differences.

## Measured

Require equal endpoint settings and per-channel initial volume within 1e-6 relative. Do not use new survey or future knowledge. Record negative checks and amend the protocol if any bridge changes are required.

## Results

The source quadrature has endpoints weighted one quarter each and midpoint one half. Initializing a new point at the interpolated level makes two trapezoids give the same storage.

The resulting August volumes on 309 and 310 were 3,235,231.5 and 4,820,469 m³. Each agreed with the solver export before subdivision. All six layouts and dates passed the starting volume tolerance.

## Physics

These are existing virtual sections. No new bathymetry or new tracer cells were inferred.

## Prediction

This check authorizes comparing dynamics. It supplies no skill evidence.

## Decision

Retain midpoint initialization and the water check for experimental use.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain midpoint initialization and the water check for experimental use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-mesh-control-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-mesh-control-20261228.json)
