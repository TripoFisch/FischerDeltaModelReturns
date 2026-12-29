# What changes if a narrow branch can enter and leave the Bay several times?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-alternate-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Splitting at every geometric boundary creates unsupported returns.

## Question

Can exact intervals or a physically constrained handoff reduce omitted and duplicated line segments without generating unsupported water routes?

## Method

Freeze the earlier 2021 SFBOFS mesh after Sturgeon’s mask, coarsening and configured East Bay cut. Keep a second comparison on its connected full-resolution counterpart and the earlier boundary-preserving alternative. Use the archived compiled Delta map lines and independently checked DWR centerlines. Keep network channel IDs distinct from zero-based element numbers. Validate the source geometry against the original hash and the compiled endpoints against the authorized historical input table. No calibration, future water data, or updates to a donor are allowed.

Use the earlier endpoint rule as control. Compare all exact wet intervals and a conservative rule that ignores proposed new interior segments shorter than 60 m or lacking independent mapped water. For an added handoff require an actual intersection with a model boundary. Preserve both the original and resolution-dependent outcomes. Use full DWR lines without added junction links as a separate check where archived shapes can be reproduced. Keep short links and curves through islands visible.

Use the three earlier focal holes plus all DWR channels as a broad check. Freeze a null test on a single crossing and a multiple-entry segment directed forward and back. Evaluate missing network line over mapped water separately from double representation inside the mesh. Count unmatched edges rather than silently granting a new hydraulic return.

## Measured

Require no change on exact, straightforward controls beyond the sample error, no increase in missing supported length or duplicated supported length on either grid and a decrease of at least a full 60 m pixel in one of them. Each proposed extra hydraulic route must have an independent reciprocal face, confirmed geometry and agreeing original DWR support. A failed support test prevents promotion.

## Results

The complete partition eliminates interval error by construction but leaves 15 new contacts without supporting physical geometry on each grid.

Ignoring short or entirely unsupported interior stretches still leaves 11 unsupported additions on each mesh and fails to retain one of the old cuts.

## Physics

Each geometric change requires a real transport path. A centerline touching a bank cannot supply one by itself.

## Prediction

No transferable predictive gain. The proposed universal split fails the existing contact controls.

## Decision

Reject both all-crossings rules and test only narrowly supported passages.

## Limitations

A polygon can intersect a simplified centerline through a bank with no navigable connection. The network’s own flows remain untouched.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject both all-crossings rules and test only narrowly supported passages.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-alternate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-alternate-20261229.json)
