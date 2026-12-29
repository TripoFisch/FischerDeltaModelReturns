# Which timestamps in the old model archive precede the archive cutoff?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-window-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The usable overlap contains 603 quarter-hour model states and excludes 1,413 later rows.

## Question

Can archived trajectories extending into January support a December-only operator test without touching the later interval?

## Method

The original import stopped on the legacy manifest label. Ownership is covered by map.sha256. A second attempt matched the source and stopped on the calendar guard before processing any contacts. The time array spans 20 December 2026 to 10 January 2027. Select only the overlap between December 2026 and the closed metadata history interval from window.json before calculating a discharge, speed, budget or error. The forecast tail is excluded even though these are simulation outputs.

Combine both import corrections in the runnable reader. Keep both earlier scripts, the same three meshes, and all hydraulic and contact checks. Compare the implementation against the original frozen script with only two local substitutions. Require the full source digest and each member digest. Record the applied cutoff in UTC, retained rows, dropped rows, cadence and availability of the first 25 hourly samples.

## Measured

Do not relax the calendar guard, source match, legacy checks or available wet support. If fewer than 25 hours survive, keep the historical pulse unsupported.

## Results

The original importer looked for the wrong ownership manifest. The corrected lookup found the earlier signed map record. The first date guard then stopped on a January tail in the archive.

After restricting each array to the December interval through the supplied history cutoff, the retained table runs from 20 December 2026 at 16:00 UTC through 26 December at 22:30 UTC. All 553 channel identities matched.

The period supports 151 full-hour samples including the start and 450 intermediate quarter-hour or half-hour samples between those hours. Two final quarter hours have no enclosing right hour.

## Physics

The same model time axis now applies to level-independent branch geometry, flow and reported section area.

## Prediction

The inputs describe an existing simulation. Their timestamps alone cannot establish what a forecaster knew at issue time.

## Decision

Use this exact pre-cutoff slice throughout. Preserve both stopped imports and preflight conditions for replication.

## Limitations

These are model fields stored in a December archive. A selected series may still be a historical reconstruction. The archive cutoff cannot establish an operational issue time.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use this exact pre-cutoff slice throughout. Preserve both stopped imports and preflight conditions for replication.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-window-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-window-20261229.json)
