# Does keeping the gate open during slack avoid an artificial surge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-restart-20261227.html) · River budgets and transport · 2026-12-27 · completed

Keeping the gate open through the preceding lull lowered early flow RMS error from 69.82 to 57.77 m³/s compared with reopening. Early level error rose from 12.38 to 12.66 cm.

## Question

Do the first hours of the Delta Cross Channel flow and local water level improve when the model avoids closing the gate during initialization?

## Method

Compare A and B with the brief scenario and original control at DLC, including both flow endpoints, de-meaned stage and first change. Report results on the 21 large readings and the later quiet readings independently.

## Measured

Require lower RMS and mean absolute error in the first eight hours at both flow and stage against both controls, with no supported band losing more than five percent RMS or five percentage points in direction accuracy. Keep both cases even on failure.

## Results

Keeping the gate open through the preceding lull lowered early flow RMS error from 69.82 to 57.77 m³/s compared with reopening. Early level error rose from 12.38 to 12.66 cm.

The original archive had level error of 3.23 cm. Ending the opening eight hours after the last strong measurement cost much of the flow gain.

## Physics

The initialization affects discharge, while the local stage still responds too strongly to opening.

## Prediction

Both end flows improved in the longer test. The stage test failed.

## Decision

Reject both opening prescriptions and preserve the controls.

## Limitations

A single historical event and a 98.5-hour gap cannot resolve the actual movement of the gate. The receipt clock is incomplete. The alternative runs use a different gate history from DSM2.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject both opening prescriptions and preserve the controls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-restart-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-restart-20261227.json)
