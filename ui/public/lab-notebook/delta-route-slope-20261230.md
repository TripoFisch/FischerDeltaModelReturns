# Can we infer the changing tide between reports without losing a reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-route-slope-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Keeping the original detail at turns of the tide protected direction. The estimated slope still raised the worst flow imbalance on November 19.

## Question

Can we infer the changing tide between reports without losing a reversal?

## Method

Reconstruct a local slope and keep five-minute detail at direction changes, uneven flow splits and sensitive storage.

## Measured

Compare five-minute solver output with reduced time histories on three previously checked development starts.

## Results

Across 4,016 quarter hours, taking one end sample produced 137,008 sign disagreements including zero versus moving water. Inferring a straight change alone still left 72,804. Saving the full transfers at sensitive junctions removed all of them.

The older constant method could miss a reverse split by 69.85 percentage points. With both directions checked, each split stayed within one point. Storage changes stayed below 0.1%.

On November 19 the worst flow imbalance rose from 0.002352 to 0.003124 cubic metres per second. The increase exceeded the limit of 0.0005.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Reject the first slope as a general replacement. Test a local junction balance check.

## Limitations

The archive measures transfers at five-minute intervals. Behavior within those intervals remains unknown.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Reject the first slope as a general replacement. Test a local junction balance check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-route-slope-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-route-slope-20261230.json)
