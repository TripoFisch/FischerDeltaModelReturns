# What can we learn from the Netherlands comparison model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-control-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The layered calculation correlates well with the observed flume limits but has larger relative error than the strongest published result.

## Question

Matching the old experiment to the same threshold is necessary before comparing numbers with a published one-dimensional model.

## Method

Check how the Delft thesis scored each formula. Distinguish a calibration result from a fixed-physics calculation. Evaluate the same metric across exactly matched runs where possible. Bound any chart transcription and do not infer a win from different definitions. Do not change physical parameters to beat a reported number.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

Use the 67 available limits across the 35 unique settings. The eight-layer 250 m case gives squared correlation 0.895 and relative RMS error 0.337. Removing the two largest discharges gives 0.884 and 0.264. Counting the repeated reference each time gives 0.318 instead of 0.337.

The dock-inspired bulk-speed limit improves the relative score to 0.215 while worsening the farthest reach in physical units. Percentage error emphasizes the shortest measured lengths.

Table 7.1 in the Delft thesis gives about 0.14 relative RMS error for the improved Kuijper and van Rijn formulation, compared with 0.38 for its standard form over all cases. The reported real-estuary results have different support and a different threshold. The relative denominator and exact weighting cannot be verified from the printed equation alone.

## Physics

Different weighting of the high-discharge cases can make a physically important failure look small in kilometres or large in percent.

## Prediction

The published thesis is a useful reference, but it does not provide matched run-level arrays for every alternative. No formal competitor tally can be assigned.

## Decision

Retain both relative and absolute scores, including failures at high flow. Require matched predictions before claiming a win.

## Limitations

The Delft report tabulates scale-model salt reach in prototype units. Only 32 of 35 distinct settings have a measured minimum. This is an idealized reconstruction. A carrier-flow check is separate from a laboratory salt score.

The 35-case Delft data have been seen. These are alternative hypotheses after the first transport screen. Freeze the same inputs across all arms. The field appendix remains withheld from fitting and evaluation until a transfer protocol is settled. Preserve all negative results.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-control-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-control-20261229.json)
