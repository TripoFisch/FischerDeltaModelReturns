# Do hourly probabilities point to the right tides at a fixed warning count?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-priority-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

At 63 Bay alerts, ranking by signed likelihood found three more events and cut false alarms by three. Five other stations had no warning allowance.

## Question

Are the highest chances more useful than the hours where the point forecast itself predicts opposing currents?

## Method

For each station count the number of hours with a sustained signed event in the direct 14-day forecast before reading any target. Flag that many hours with the largest single signed probability from each path forecast, breaking ties by earliest hour, choosing the negative direction on an exact sign tie, leaving zero chances unflagged. Compare at identical target support with the direct point forecast. Retain zero-budget sites, unavailable hours and false calls. Repeat at the same budget using the interaction velocity law with its own prelaunch residual paths.

## Measured

Keep 2 cm/s in each layer for at least two consecutive readings in opposite directions. Use the first qualifying pair in each fixed UTC hour and preserve both directions and neither. Use all ten valid six-minute slots in an hour, otherwise omit the entire hour. Require 80% of hours per station, report every failure. Require a lower three-way probability error than both historical frequency and point calls for the Bay and the other sites, with no station worse by over 5% than the past rate. For any warning claim require at least as many signed hits with no extra false calls in both groups. A wrong direction counts as false and misses the correct direction. No promotion. Also require matched retained warning counts. Reject a general gain if a campaign loses hits.

## Results

Direct calls found 39 of 72 Bay events and made 24 false calls. Ranking full paths at the same 63 alerts found 42 with 21 false. Shuffling yielded 41 and 22. Constant offsets and the interaction path each gave 40 and 23.

Outside the Bay, only Deer Island Light had a positive allowance. Direct and path calls both found six events with eight false alerts. Constant offsets found seven with seven false.

No campaign lost hits at the direct budget, but five stations had no chance to improve under that rule. The station-level error limit also failed in the underlying probability test.

## Physics

A signed probability can rank hours even when the most likely class is no opposition. The inherited count can suppress that information entirely.

## Prediction

This small matched-count gain needs a transfer test. No alert volume or cost has been validated with an operator.

## Decision

Keep the ranking as a candidate. Test a volume tied to each instrument’s own recent event history and carry both tests to other coasts.

## Limitations

Development replay on the nine already scored instruments. Use only historical paired errors, history profiles and sealed point predictions as inputs. Derive the target from the measured profiles only during scoring. This is a new hourly question, not a replacement for the six-minute result. Threshold and support are diagnostic, without independent evidence of gauge accuracy, warning costs or an operational forecast. No further retrieval, no use of the reserved experiments.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-priority-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-priority-20261229.json)
