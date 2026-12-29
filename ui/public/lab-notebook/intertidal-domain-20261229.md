# Restore the larger Bay survey after the western edge guard stopped the first dry run

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intertidal-domain-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The first route check stopped at a short survey edge. Restoring the published larger survey recovered both grids.

## Question

Can we reproduce the two current grids and their split channels exactly using the final archived survey extent?

## Method

The first route.py invocation stopped at the older western-edge guard before any path or tide scores. It loaded the archived short rectangle rather than the later enlarged control. Retain this file, failure and all six original plans. Import the final prism_domain.EXTENDED source on the same 60 m spacing, verify the short overlap byte for byte, and use the archived contact and contiguous opening rules. Keep the route assignment, patch tests, terrain, tide frequency and all numerical thresholds unchanged.

Use the original code paths and assert equal cell IDs, volumes and every face attribute against the earlier stored 300 and 600 m controls before inspecting storage. Restore both survey clocks and phase splits unmodified. Verify that no new storage opens an ocean handoff. No candidate can supply new river or sea flow across the patch boundary.

## Measured

Require no ocean leak, an intact gate and handoff, the previous exact source checks and a successful independent connectivity test for every prescribed threshold. A failed input leaves the original activation labs pending. Do not alter an ID, threshold, geometry or reference to secure agreement.

## Results

The overlap checked against the short source with the same bed and display mask. The expanded domain had one western gate and no uncontrolled ocean connection.

The original hydraulic surface, 1,132.65 km², and volume, 7.230 billion m³, agreed on the two pressure spacings. All 7,121 and 26,431 face records matched their controls.

## Physics

This verifies the spatial support of the replay with the earlier extent, while leaving unresolved gates and narrow channel geometry explicit.

## Prediction

The stopped run produced no skill comparison.

## Decision

Use the restored extent and keep the original guard, correction record and separate registrations.

## Limitations

The early rectangular guard reflected the extent of the source image. It gives no signal about the effect of tide-dependent water storage.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the restored extent and keep the original guard, correction record and separate registrations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intertidal-domain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intertidal-domain-20261229.json)
