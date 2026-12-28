# Does spreading the flow only below the Bear junction work better?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-storage-join-20261227.html) · River budgets and transport · 2026-12-27 · completed

Spreading tributary flows only below the Bear junction lowered first-transit RMS in April but raised it in May through October and in November.

## Question

Do we lose the signal too early by smoothing each incoming creek before it meets the Feather?

## Method

Keep the original three fixed travel times. Translate each of the two upstream paths to the confluence first. Then run the two shared downstream reservoirs with those original times. The translation is evaluated at exact shifted times using the last available value after issue. Require adjacent quarter-hour records for interpolation and never extrapolate an unavailable past. Hold the full signal only after the corresponding lag has elapsed. No derivative change here.

## Measured

Check pressure to introduce a signal before the physical tributary can arrive. Require the same support and loss rules as the section test, report the common and changed start counts and compare the output before and after the join.

## Results

Spreading tributary flows only below the Bear junction lowered first-transit RMS in April but raised it in May through October and in November.

April RMS changed from 13.22 to 11.88 m³/s, but hours 1–6 lost 5.62%. Warm-season RMS rose from 4.93 to 5.06. November rose from 10.32 to 10.36. More issue times passed warmup under this rule.

## Physics

The translated upper reaches preserve a front before the downstream storage smooths it. This does not establish a unique location for real storage.

## Prediction

The common comparisons did not support a change across seasons.

## Decision

Reject this alternative and preserve the timing evidence.

## Limitations

The historical Gridley section represents a different part of the river. Calibration sites, retrodicted measurements and overlapping starts limit the conclusions. No common provider issue was available.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject this alternative and preserve the timing evidence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-storage-join-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-storage-join-20261227.json)
