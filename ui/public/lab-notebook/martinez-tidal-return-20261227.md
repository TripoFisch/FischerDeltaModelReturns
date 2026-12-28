# Return the missing tide to the Martinez salt input

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-tidal-return-20261227.html) · Delta salinity · 2026-12-27 · completed

Repeating the previous lunar day raised Martinez RMS error from 4,166 to 4,770 µS/cm and inland daily error from 747.5 to 830.9.

## Question

Does repeating the last lunar day of the salt signal improve water quality inland as well as at Martinez?

## Method

November 19, 2026 at 12 UTC. Keep the original 553-channel control, all flows and all analysis settings. Change only incoming conductivity at node 361 after origin. Cycle the last 24 hours 50 minutes of the pre-issue, hourly-held boundary values on the five-minute solver clock. Preserve the last tidal-day mean by repeating whole samples without a fitted offset or multiplier.

## Measured

Test against MRZ at exact matching times and against all 58 eligible withheld station-day means through the end of the archived 332 hours. Compare initialization, free branch and persistence. Score MAE, RMSE, signed bias, lead bands 1–2, 3–5, 6–10, 11–14, day 14, and station regressions. Count flood exchange and incoming salt load separately. Require unaccounted salt below one part per million. Disclose partial coverage.

## Results

Repeating the previous lunar day raised Martinez RMS error from 4,166 to 4,770 µS/cm and inland daily error from 747.5 to 830.9.

The mean input rose slightly, but the concentration weighted by incoming water fell from 23,376 to 20,565. Port Chicago error rose 58%.

## Physics

Repeating a concentration pattern changes its alignment with incoming water. The budget verified the lower incoming load.

## Prediction

Both the boundary and withheld station criteria failed.

## Decision

Reject simple tide repetition for the sea input.

## Limitations

One sparse historical event, 58 measured station-days and a partial final day. Uncertain issue-time revisions.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject simple tide repetition for the sea input.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-tidal-return-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-tidal-return-20261227.json)
