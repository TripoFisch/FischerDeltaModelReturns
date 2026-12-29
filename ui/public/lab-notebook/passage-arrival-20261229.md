# How much of the five-minute transfer delay is real motion and how much is sampling?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-arrival-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

At a 30-second exchange all 48 cases reached the correct return within a minute. A recorded event still exposed an independent error in the backward position.

## Question

Do shorter calls or explicit timing at the first crossing improve two-way travel timing for the same continuous network?

## Method

The native regional engine moved all registered cases to their expected branch with no loss, but all 300 second steady cases returned late under the original timing criterion. Preserve those results. Compare the existing traces with a new sequence of calls. First, use the unmodified regional engine but call it at intervals no longer than 30 seconds. For a second alternative advance the first call to the exact ray-crossing time plus 0.01 second and return to five-minute exchanges. Evaluate steady through-flow and flow reversal, both directions, both topologies and backward trajectories. Add 5 second calls as a numerical reference if practical.

Estimate the time at which a parcel re-enters the Bay using its displacement from the launch point and known local velocity only in steady uniform outlet tests. Verify displacement collinearity with the outlet normal, local geometry, no intervening reflection and agreement of estimated time with independently recorded solver event times before interpreting such a reconstruction. If backward displacement uses the entire step preserve that observation as a warning. Use the observed first return as primary. Report absolute timing, final position and agreement with reference clocks.

## Measured

Require no wrong destination, no lost mass and the original one-exchange-plus-60-seconds timing criterion. For short clocks require absolute timing error below one minute on the full steady and reversal test. Examine the reciprocal first-return marker and final position separately. No acceptance on inferred motion alone.

## Results

All 288 scenarios reached their intended recipient and conserved mass. Two strict timestamp comparisons on the event-directed clock required a separate arithmetic audit.

The steady five-minute internal handoff was 319–340 seconds late while the first sampled return was 439–515 seconds late. Advancing the first call to the predicted intersection reduced the internal lag to 22–43 seconds, yet the sampled return still lagged by 142–218 seconds.

Every 30, 15 and 5 second sample met the sub-minute condition. In all 72 steady forward cases, position agreed with the recorded event. In all 72 backward cases, the inferred travel duration was too long.

## Physics

An earlier first call helps the receiving solver, but a coarse second call can still hide the instant of return. A reverse trace also needs its own entry-time rule.

## Prediction

The recorded solver event is a check on the internal clock. The prescribed travel time is a separate model control.

## Decision

Keep 30 seconds as the coarsest tested uniform sub-minute check. Retain the original failures, audit the backward clock comparison and test an isolated return-time correction.

## Limitations

The initial-contact calculation assumes the prescribed current before the first crossing. A real unsteady field would need event detection and cannot know a future crossing exactly.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep 30 seconds as the coarsest tested uniform sub-minute check. Retain the original failures, audit the backward clock comparison and test an isolated return-time correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-arrival-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-arrival-20261229.json)
