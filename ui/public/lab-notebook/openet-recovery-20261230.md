# Can we recover older dates without slowing down a return to normal service?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/openet-recovery-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Keeping a fresh probe every third poll helped after long outages, yet both alternatives missed recoveries to a service still several days behind.

## Question

Do protected recent probes or an alternating deep request recover useful weeks while preserving the ordinary retry cadence?

## Method

Retain the original 0, 7 and 14 day rotation as control. Test both alternatives only after all three cutoffs return 404 or no data. For both, leave the following zero-day probes unchanged. A recent success, an unexpected error or an interruption immediately clears the special mode.

Candidate A alternates a cycle of 21 and 28 days with a cycle of the ordinary 7 and 14 days. Candidate B first tries 28 and 35 days then moves one week toward recent dates after an accepted older endpoint, with no change to the every-third fresh probe. Each site is independent. Stop special handling when ordinary support is restored. Never schedule an extra call.

Replay earlier cases and two offsets plus externally imposed recoveries after each possible attempt from day 6 to 28 following delays of 15, 21 and 32 days. Test recovery to zero, four and ten days. Include asymmetric failure at one box and alternating quota rejection. Use only previous poll results, no new observations. Compare common seven-day support to the original rotation, with no guard relaxation.

## Measured

Time to full common day, number of missing weeks, lag in completed dates relative to known support, worst recovery penalty, request count and any change to short-lag outcomes.

## Results

Both alternatives exactly matched the ordinary rotation on all 30 constant short-delay cases. Each schedule used 96 calls per simulated month. After long delays, in the 44 constant or asymmetric scenarios, the number of days with no eligible week fell from 66 to 24 with alternating probes and to 3 with probes moving toward recent dates.

A change in service was more difficult. In 216 recovery cases, alternating probes took longer than the original to reach the first recovered target in 48 cases. The second alternative took longer in 110. The worst gaps behind the original were 23 and 28 days, respectively.

For example, a provider initially 15 days late resumed with a four-day delay on day six. The original reached that target six days later. The alternatives took eight and fourteen days. Waits that run past day 30 are censored at the end of the test.

## Physics

A complete week requires seven days for all six boxes. These tests change neither the estimated depth nor the hydrology.

## Prediction

No live forecast error or actual provider recovery is established.

## Decision

Reject both schedules. Missing a week less often under constant delays cannot justify losing available data when service recovers.

## Limitations

The ordinary 404 might have an entirely different cause. Scripted delayed endpoints model only one possible behavior. Do not deploy on a loss during service recovery.

## Reproduction

With both validation folders available, run python tools/validation/openet_recovery_20261230/transitions.py and compare with trials.csv. Cases in parentheses give the initial delay, change day and final delay. Wait is relative to the change day. Each control column ends in 0.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The 216 recovery transitions expose the cost of moving the second and third request of a cycle too far into the past. No change to the poll schedule.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/openet-recovery-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/openet-recovery-20261230.json)
