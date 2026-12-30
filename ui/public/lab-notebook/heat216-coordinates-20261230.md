# Can an offshore forecast recover after losing its coordinates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-coordinates-20261230.html) · Bay and coastal interfaces · 2026-12-30 · completed

An ocean data file can contain every current and temperature value but omit the labels needed to locate them. The trial checked for those labels before accepting a file and again when reading older files. It recovered in all 30 simulated omissions, up from 4.

## Question

Will requiring each hourly field to identify its location, time and sampled depths prevent a malformed file from blocking future forecasts?

## Method

The three-dimensional current, salt and heat layers need horizontal positions, a clock and depths. A free-surface elevation uses the same horizontal positions and time without a depth axis. Presence checks cannot establish that coordinates coincide.

Compare a frozen runner against checks for required coordinate keys at download and when reading cached subsets.

Omit one axis per generated file. Exercise both the download path and a previously registered subset with exactly the same omission. Require valid, unshifted coordinates before replacing an earlier forecast.

## Measured

Fifteen required product and axis pairs, each removed from a new subset and a previously accepted subset. Track registered files, prior publication bytes, recovery calls and the oldest forecast check.

## Results

Registered before attempting the synthetic omissions.

The original code recovered only the four fresh downloads missing time. The other 26 cases raised 20 missing-key errors and 6 depth validation errors without completing the retry sequence.

The candidate passed all 15 download and all 15 previously registered cases. Each retained the earlier publication, fetched exactly one affected product on retry, and restored the full window. The check time stayed at hour 9 or 10, even though recovery took place at hour 11.

Both versions passed the other 38 checks. A depth-free surface elevation worked. Files with shifted longitude, latitude or depth continued to be refused. The complete result was 42 of 68 for the control and 68 of 68 for the candidate.

Reapplying the saved patch to the pinned runner reproduced all 68 case outcomes in each arm.

## Physics

Currents, salinity and temperature must identify their depth layers. Surface elevation has no depth layers. The candidate enforces those requirements and leaves the checks for displaced coordinates in place.

## Prediction

These generated files test recovery only. The experiment gives no evidence of a change in offshore forecast accuracy.

## Decision

Retain the required-coordinate checks for separate integration. Only the isolated copy was changed. No operating cache, publication or solver was changed in this experiment.

## Limitations

A synthetic fixture can demonstrate a recovery path without establishing the prevalence of missing coordinates in real provider files. No real observations or protected forecasts are used.

This detects absent axes. It does not correct shifted grids, malformed coordinate values or missing time units. The test does not measure storage during a prolonged outage or validate a live provider response.

## Reproduction

Use the instructions in the evidence with a separate checkout of 09d0fc690. The probe verifies the source and fixture hashes, imports the chosen runner from scratch and compares the same generated cases. The two geographic checks are outside this experiment.

## Record history

- 2026-12-30 · Registered the recovery and physical safety criteria at 2026-12-30T19:30:43.876855+00:00.
- 2026-12-30 · Completed both comparisons at 2026-12-30T19:34:50.880799+00:00. After the first control run, the reporting script was corrected to identify tests outside the package tree by filename. A repeated control returned the same 26 failures. No eligibility rules or cases changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-coordinates-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-coordinates-20261230.json)
