# Can we finally isolate the effect of an opening?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-retest-valve-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The repaired one-way outlet let the same opening be split without changing the answer materially.

## Question

Does the minimum-residual check valve preserve a coincident split as well as a shut branch?

## Method

Use only the first predeclared one-way equation that passed the closed-layout check, as a numerical research control. Recheck the physically identical 90/10 coincident wet split at all six starts against the single-port solve using this same law. Compare gate inputs and integrated substeps. Check the endpoint law and full warm and replay series.

## Measured

Require the same 1e-5 relative limit for full discharge, volume and EC. If it fails do not retain a coincident split. A fixed-layout study requires the separate all-closed control. No forecast promotion of the numerical experiment.

## Results

All six coincident split checks passed on the direct minimum residual. The initial formulation passed just one.

The separate closed controls also passed on all six. The supported case retains the same operating rules and total conductance.

## Physics

The direct inequality addresses a spurious change in flow direction at the one-way orifice.

## Prediction

This is a necessary numerical check for studying marsh outlets. It does not test a forecast.

## Decision

Retain the control pair for local research. Keep public solver defaults intact.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the control pair for local research. Keep public solver defaults intact.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-retest-valve-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-retest-valve-20261228.json)
