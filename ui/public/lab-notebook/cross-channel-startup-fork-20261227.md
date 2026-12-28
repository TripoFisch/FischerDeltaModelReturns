# Does a continuous opening prevent false Sutter reversals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-startup-fork-20261227.html) · River budgets and transport · 2026-12-27 · completed

Six new false reversals at Sutter persisted when the model stayed open through initialization instead of reopening at issue.

## Question

Are the early flow errors at Sutter caused by suddenly reopening a previously closed gate?

## Method

Recheck SUT and SSS, SDC and their sum, Freeport, Georgiana Slough, GES and First Mallard, plus stage at GSS, SDC and FPT. Report changes at Sutter and count direction errors and water budgets.

## Measured

Require fewer false upstream readings and lower RMS and mean absolute flow error at SUT against both controls, first eight hours and all times. Require no supported neighbor loss over five percent in RMS or five percentage points in direction accuracy.

## Results

Six new false reversals at Sutter persisted when the model stayed open through initialization instead of reopening at issue.

The earlier expiration avoided those reversals but raised eight-hour Sutter RMS error from 26.41 to 33.24 m³/s. Both storage checks passed.

## Physics

The abrupt reopening alone cannot account for the adverse upstream response.

## Prediction

Six overlapping comparisons breached the limit against the original control for each alternative.

## Decision

Retain existing gate operation and pursue local flow partition and storage evidence.

## Limitations

A single historical event and a 98.5-hour gap cannot resolve the actual movement of the gate. The receipt clock is incomplete. The alternative runs use a different gate history from DSM2.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain existing gate operation and pursue local flow partition and storage evidence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-startup-fork-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-startup-fork-20261227.json)
