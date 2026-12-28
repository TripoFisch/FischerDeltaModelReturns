# Can the previous tide distinguish slack from a real stop?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-phase-20261227.html) · River budgets and transport · 2026-12-27 · completed

Checking the preceding lunar day made 171 errors against subsequent activity, compared with 632 for the current rule and 79 for the eight-hour extension.

## Question

Does a similar lull one lunar day earlier discriminate between tidal slack and a gate that stays quiet?

## Method

Extend an open run only if the earlier eight-hour extension qualified and the previous lunar day also shows slack and recovery. Sample the observed discharge one lunar day (twice 12.4206 hours) earlier at the last observation, then every hour through eight hours later. Require both bracketing readings no more than an hour apart, linearly interpolated. Require predicted initial magnitude below the gate threshold and at least two strong future estimates. Use current rule for all unsupported extensions. Score identical labels and starts, report changed cases, monthly false opens and false shuts and storm issue.

## Measured

Compare against the truncated current rule and unconditional slack extension. Require fewer total mistakes than each alternative and neither type more frequent than the current rule overall or in any month with both classes and 96 starts. Check future mutation, missing support and abbreviated records.

## Results

Checking the preceding lunar day made 171 errors against subsequent activity, compared with 632 for the current rule and 79 for the eight-hour extension.

False openings dropped from 45 with the extension to 17. The current rule had six. The preceding day also missed the storm pulse at issue.

## Physics

Tidal repetition gives some evidence for slack but a single previous tide can differ materially.

## Prediction

This check missed 154 active windows and failed the quiet-period requirement.

## Decision

Reject the prior-day condition as a replacement.

## Limitations

The 3,011 measurement-time starts overlap. No starts had confirmed receipt times. The gate movement is inferred from activity without independent operational evidence.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the prior-day condition as a replacement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-phase-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-phase-20261227.json)
