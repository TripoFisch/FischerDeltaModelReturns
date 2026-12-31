# Did the Delta Cross Channel carry water while the gates were shut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-log-20261231.html) · Forecast scoring · 2026-12-31 · completed

On November 19 the archived control called for a shut cross channel more than four days before the recorded closure. Gate flow missed badly while the operator reported open. The larger combined slough error came later, after the closure.

## Question

Did gate timing or sustained passage during documented closures coincide with the error shared by Sutter and Steamboat?

## Method

Check dates and source availability in the public Reclamation action log, notices and operating guidance. Separate the dated notice from a verified receipt. Compare each gate request to the settings actually handed to Sturgeon's solver on every five-minute step.

Use the original six development starts, one historical archive, four hydraulic cases and all previously registered station positions. Check both ends of the gated channel and its interior meter. Exclude one hour either side of actions and repeat with one-hour timing shifts.

Count sustained passage during closures and prolonged exact zero flow during openings. Preserve small rates, reversals, storage and common support. Compare the two sloughs against the measured gated channel and the two main river stations.

## Measured

Independent gate actions and notices, minutes of clock mismatch, modeled input settings, signed gate-head flow, discharge error and common counts before and after each action.

## Results

There were 11 distinct logged changes during the six assessment windows. Only the October 5 closure had a dated notice found before its launch. No verified pre-issue delivery was established for a future action. The posting for the November 23 closure cited the Knights Landing fish index.

The input agreed with every recorded setting sent to Sturgeon's solver in the three configurations. On the November 19 launch, all 1,212 five-minute intervals of stable logged opening requested zero. None exceeded 5 m³/s in magnitude at the gate entrance. Small residual rates mean the test for six hours of exactly zero flow is much stricter.

Across 33 usable observations while the operator reported open, linked-case error at the interior DLC meter was 194.27 m³/s. It was 3.27 across 901 observations while closed. In contrast, the two sloughs together missed by 35.76 while open and 107.65 while closed, using 399 and 916 paired samples respectively.

At Freeport the linked-case error grew from 36.17 m³/s while open to 261.49 while closed. These are different groups of observations. Requiring all five gauges on the same clocks left 893 stable November samples. No case met the minimum support for a gate explanation on two independent later starts.

## Physics

The gate acts at the head of the channel. Its downstream end can still move with the tide when the gate is closed. A count of exactly zero rates alone can miss an incorrect closed command. A large discrepancy at the gate also need not be the cause of an upstream flow error.

## Prediction

The November issue starts from a gate command inconsistent with the historical log. This explains why the mechanical response warrants scrutiny. The evidence does not justify forcing subsequent operations from an event record that was not available at launch.

## Decision

Preserve the original settings. Audit the raw input and test independent conditional operations without assuming knowledge of a future closure.

## Limitations

The earlier November 5 operator posting was visible in a cached index for the same file replaced on November 23. Calendar dates alone do not establish the minute of delivery.

These are previously studied historical cases. Operator actions, station support and modeled gate rates must be checked separately. A small measured sample during the last opening limits conclusions.

## Reproduction

Use the action and notice extracts, cross_flow.py, grade_cross.py and verify_cross.py as described in reproduction.md. Rebuild fork-balance first.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Preserve the original settings. Audit the raw input and test independent conditional operations without assuming knowledge of a future closure.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-log-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-log-20261231.json)
