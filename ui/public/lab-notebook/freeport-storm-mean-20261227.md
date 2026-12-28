# Can a measured tidal mean protect Sacramento flows from the wrong storm forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-storm-mean-20261227.html) · River budgets and transport · 2026-12-27 · completed

Holding the Sacramento inlet at the last tidal mean reduced summed flow error from 219.24 to 132.97 m³/s overall. It more than doubled error in the first two days.

## Question

Do the late errors propagate from the prescribed Sacramento inflow? What is the cost of keeping a complete pre-origin tidal mean instead?

## Method

Use the same published November storm and the same network with one change. Keep the last complete 25-hour USGS Freeport mean after November 19 at 12 UTC at the Sacramento inflow. Replace only the post-origin forcing, retain its conversion and exact model accounting, other flows and rules. Compare Sturgeon on original forcing, this controlled alternative, original DSM2 and last gauge reading on identical times at FPT, 11447650, SUT, SSS, SDC and First Mallard.

## Measured

Report pre-origin hydraulic identity, applied volumes, five-minute local storage and node closure, and quarter-hour error, bias and false reversals across all common samples and by fixed lead groups 1–2, 3–5, 6–10 and 11–14 days. Count gaps. Explicitly test adverse short-lead results and track the remote tidal response.

## Results

Holding the Sacramento inlet at the last tidal mean reduced summed flow error from 219.24 to 132.97 m³/s overall. It more than doubled error in the first two days.

The fixed inflow reduced late error but caused 80 false negative flows at Sutter. All 2,065 archived samples through issue matched.

## Physics

Changing one upstream input removed 181 million m³ from the archived forecast. The downstream response is real in this model. This does not support a constant replacement.

## Prediction

Days 1–5 worsened. Days 6–14 improved. DSM2 retains its original forcing and is not a fair competitor for this alternative.

## Decision

Reject the constant replacement. Investigate how much of the later inflow forecast can be supported by upstream storage and travel.

## Limitations

This sensitivity was chosen after identifying a high-flow error. It needs separate low-flow and rising-flow tests.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the constant replacement. Investigate how much of the later inflow forecast can be supported by upstream storage and travel.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-storm-mean-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-storm-mean-20261227.json)
