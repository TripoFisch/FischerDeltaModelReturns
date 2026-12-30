# Can an earlier tide warn that the proposed delay will move a peak the wrong way?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-pulse-veto-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The older half of the week agreed with the proposed timing at Mallard, even when that timing made the next day worse. None of the three checks caught the miss.

## Question

Do independent checks within the preceding week prevent large first-day losses from shifting a salt wave?

## Method

Use the previous four reporting scenarios, stations and masks with the same shifted wave and rate midpoint and unchanged continuous control. Reproduce all earlier predictions. For each prior week infer the existing wave and rate shifts on cycles one to three. Reserve cycles four to six for an independent compatibility check. Use the original time differences and matched interior against the first simulated tide. Do not fill any missing measurement across a gap.

First, veto the whole midpoint adjustment unless the earlier half of the week supports the same direction from an independent wave or rate estimate and neither provides an opposing direction. Second, test how well the combined change predicts those three earlier cycles after removing each paired mean. Require lower squared error on at least two cycles with 62 or more valid samples. Third, a high-risk alternative projects the measured residual onto the proposed midpoint correction after centering. Take the median of the three coefficients clipped to zero through one with a zero vote for an unsupported cycle or flat correction. No choice of estimator, coefficient or shift by site. Retain the original decay and floor after the guard.

Check immediate, one-hour, six-hour and inflated-reading inputs on the locked delivery comparison. Score days 1, 5 cumulative, 14 alone and full. Check individual wins and comparator margins on 21 and 15 matches. Count regressions against the continuous control and the previous midpoint. Require a better five-day and overall RMSE and MAE versus the continuous control with four improving dates, no losses over 5 percent or lost comparator or holding wins on those horizons, and no remaining day-one losses over 5 percent. Quantify how much of the previous midpoint improvement survives. Inspect coverage separately.

## Measured

Shift agreement, early losses, corrected mean errors and margins against both earlier methods and QUAL by reporting scenario.

## Results

At Mallard on October 3, the unshifted first-day error was 821.1 µS/cm and the wave and rate midpoint gave 904.5. All three checks left that higher error unchanged. One-hour delay and the artificial spike had the same problem. With six hours missing the estimated time adjustment was zero, but error was already 1,149.1.

At five days the continuous control averaged 283.20 and the earlier midpoint 279.21. Direction agreement, majority vote and projection gave 279.97, 279.47 and 279.59. All retained at least 80% of the five-day reduction. Over both weeks the corresponding numbers were 309.12, 307.16, 307.50, 307.29 and 307.34. All three checks increased the average error compared with the midpoint in all four reporting scenarios.

The majority vote worsened 18 of 210 five-day cases compared with the midpoint, including one loss over 5%. Against the unshifted control no candidate lost more than 5% over either main horizon or surrendered a prior win over QUAL or holding. The vote retained 17 of 21 five-day QUAL wins with a mean advantage of 343.7 µS/cm and 19 of 21 overall with an advantage of 284.1.

## Physics

Similar timing across six earlier tides cannot guarantee the next turn. The retrospective shift may be inconsistent with the current state even when the older cycles agree.

## Prediction

The first-day requirement failed. Each alternative also gave up part of the regional improvement from the unguarded midpoint. These are conditional reconstructions.

## Decision

Reject all three checks as safeguards. Next test continuity at the time of launch and independent station timing without conditioning on any gauge identity.

## Limitations

The two parts of the historical week are not independent weather periods. Verification reuses six historical replays with reconstructed inputs.

## Reproduction

Run the guide with the four locked scenarios. All 37 combined checks passed. Independent repeats agreed on all 24 forecast locks and all four result files.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified that all six launches have 673 historical timestamps and that no interpolation bridges a missing sample.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-pulse-veto-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-pulse-veto-20261230.json)
