# Can the current solver reproduce the archived November Delta storm?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/november-solver-audit-20261227.html) · Coupling and restart · 2026-12-27 · completed

The own-water replay reproduced the archived hydraulics and free conductivity predictions exactly. The gauge archive provided only 58 of the earlier 111 withheld station-days.

## Question

Do the current local solver and earlier November inputs still yield a reproducible water and conductivity replay?

## Method

Use the archived November 19 12 UTC storm replay, its own-grid 21-day driver and the original withheld stations. Verify the materialized research inputs before and after. Use the same untouched model geometry from that study as a control, with the current solver. Analyze both the freely running and the once-initialized branches. Compare the original published own-water summary on identical paired support. Other input changes must be reported.

## Measured

Check 332-hour coverage, station-days, paired daily means and absolute error, changed inputs or outputs, water and conductivity diagnostics where exported, runtime and memory. Stop if outside the numerical budget or the historical inputs cannot be validated.

## Results

The own-water replay reproduced the archived hydraulics and free conductivity predictions exactly. The gauge archive provided only 58 of the earlier 111 withheld station-days.

Eight analysis gauges contributed instead of 34. Port Chicago worsened after initialization. None of the four sites reporting in the final 20 hours improved.

## Physics

Both branches closed the conductivity-volume ledger within 0.000012 percent of final content.

## Prediction

The historical observation inputs differ, so changes in initialized scores cannot be credited to the model.

## Decision

Retain the hydraulic replay as a control. Exclude unmatched observation comparisons from model selection.

## Limitations

One previously examined storm. The 332-hour horizon is four hours short of two weeks. The gauge archive lacks three of the eight withheld stations at the required coverage.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the hydraulic replay as a control. Exclude unmatched observation comparisons from model selection.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/november-solver-audit-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/november-solver-audit-20261227.json)
