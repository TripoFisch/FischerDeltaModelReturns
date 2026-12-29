# Does the sequence of tidal errors matter over an hour?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-order-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Scrambling time order underestimated sustained events. A single offset lasting one hour performed almost as well as the complete path.

## Question

Would we get the same result by breaking the time order or keeping one common offset for the whole hour?

## Method

As two alternatives, first shuffle the path indices independently in each six-minute slot with a fixed seed and keep the two depths together. Then keep the first signed error pair of each path fixed for all ten slots. Keep the other settings identical. Compare the hourly outcomes, expected incidence and probability accuracy.

## Measured

Keep 2 cm/s in each layer for at least two consecutive readings in opposite directions. Use the first qualifying pair in each fixed UTC hour and preserve both directions and neither. Use all ten valid six-minute slots in an hour, otherwise omit the entire hour. Require 80% of hours per station, report every failure. Require a lower three-way probability error than both historical frequency and point calls for the Bay and the other sites, with no station worse by over 5% than the past rate. For any warning claim require at least as many signed hits with no extra false calls in both groups. A wrong direction counts as false and misses the correct direction. No promotion. To infer a benefit from time order, require lower average error than both alternatives in each group.

## Results

The Bay saw 72 events. Complete paths expected 57.1, shuffled paths 27.4 and constant offsets 60.2. Outside the Bay the corresponding values were 51 observed and 58.0, 14.4 and 60.2 expected.

Bay scores were 0.078970 for a path, 0.095687 after shuffling and 0.078572 for a constant offset. Elsewhere they were 0.043756, 0.045448 and 0.043879.

Even the stronger constant-offset Bay calls caught 19 events with five false calls, versus 39 with 24 false calls from the direct forecast. Neither approach met both requirements.

## Physics

Persistence within an hour is important when two consecutive readings must agree. Much of the signal survives holding the error fixed.

## Prediction

The comparison supports temporal dependence. It does not establish the full residual path as the best representation.

## Decision

Reject a universal advantage for the full path. Test the common offset separately from a clock shift.

## Limitations

Development replay on the nine already scored instruments. Use only historical paired errors, history profiles and sealed point predictions as inputs. Derive the target from the measured profiles only during scoring. This is a new hourly question, not a replacement for the six-minute result. Threshold and support are diagnostic, without independent evidence of gauge accuracy, warning costs or an operational forecast. No further retrieval, no use of the reserved experiments.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-order-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-order-20261229.json)
