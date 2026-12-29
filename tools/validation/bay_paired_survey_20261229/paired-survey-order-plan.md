# Does the sequence of tidal errors matter over an hour?

Registered December 29, 2026 UTC before evaluation.

Would we get the same result by breaking the time order or keeping one common offset for the whole hour?

As two alternatives, first shuffle the path indices independently in each six-minute slot with a fixed seed and keep the two depths together. Then keep the first signed error pair of each path fixed for all ten slots. Keep the other settings identical. Compare the hourly outcomes, expected incidence and probability accuracy.

Keep 2 cm/s in each layer for at least two consecutive readings in opposite directions. Use the first qualifying pair in each fixed UTC hour and preserve both directions and neither. Use all ten valid six-minute slots in an hour, otherwise omit the entire hour. Require 80% of hours per station, report every failure. Require a lower three-way probability error than both historical frequency and point calls for the Bay and the other sites, with no station worse by over 5% than the past rate. For any warning claim require at least as many signed hits with no extra false calls in both groups. A wrong direction counts as false and misses the correct direction. No promotion. To infer a benefit from time order, require lower average error than both alternatives in each group.

Development replay on the nine already scored instruments. Use only historical paired errors, history profiles and sealed point predictions as inputs. Derive the target from the measured profiles only during scoring. This is a new hourly question, not a replacement for the six-minute result. Threshold and support are diagnostic, without independent evidence of gauge accuracy, warning costs or an operational forecast. No further retrieval, no use of the reserved experiments.
