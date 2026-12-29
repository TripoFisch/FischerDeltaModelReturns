# What if terminal pumps draw from resident water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-feedback-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Exchanging some of the salt in terminal withdrawals with the adjacent Tom Paine cell lowered five-period error from 472 to 424 µS/cm. The fully mixed limit did better on average and failed September’s final day at the surveyed platform.

## Question

When a drain and pump share a channel end, does accounting for the mixed water actually removed improve both the gauge and downstream transport?

## Method

Change the salt carried by each terminal outflow, balancing the change in the existing first water cell. Hold the source schedule, all water and the operation clocks fixed.

## Measured

Reversals, salt mass and withdrawn load, stability, step dependence, local and full regional conductivity scores and lead-band harm.

## Results

All 80 synthetic exchange checks closed. The zero limit reproduced every stored array on all six dates. Across the 24 paired runs, substep counts and hydraulic histories matched their originals. The largest measured terminal salt imbalance was less than 1.6 parts in 100 million by the registered normalization. The conservative swept fraction stayed below 0.079 per substep. No non-target or western conductivity sample changed.

The original instrument guard assumed no existing network split. September’s initialization did enable separate river routing. Keeping the control and checking for disjoint ports, nodes and cells at every active step restored exact identity. Each September replay verified 42,887 split-active substeps and each November 19 replay 40,003.

The mapped fraction of 0.299 reduced registered error on all five ordinary dates, averaging 423.54 µS/cm against 472.18. At the platform all five also improved, averaging 489.60 against 572.82. The later November 19 supplement moved from 475.81 to 464.64 at the registered point and 454.84 to 449.80 at the platform.

This fraction had no 5% lead veto at either location or on any regional station period. Hourly and most influential reading checks preserved the full-period sign five times out of five. At the registered point on October 3 the improvement was just 0.27 µS/cm and changed sign under a +0.5% measurement stress.

Giving withdrawals fully mixed water and using rapid stirred exchange lowered registered averages to 337.39 and 337.23 µS/cm respectively. At the platform, September 3’s last day worsened 9.87% and 9.90%. Both fail the sensor-position safeguard.

For the original, fully mixed, stirred and partial cases the regional mean of 233 error scores was 433.93, 431.03, 431.03 and 432.88 µS/cm. Each beat holding in 96 of 231 comparisons. At Tom Paine this stays two wins in five complete windows. The target has no direct DSM2 pairing, and every scored concentration elsewhere stayed unchanged.

## Physics

The terminal source and withdrawal can interact with resident water conservatively without moving the gauge, changing the water held or inventing a new flow. The estimated contact fraction comes from the visible geometry and the model’s first cell. It has not been measured as a hydraulic split.

## Prediction

The partial mixture qualifies for the registered doubled-clock challenge. Full mixing fails the alternative location on one late lead. The apparent gain at one ordinary date is smaller than a plausible observation-scale error.

## Decision

Take the partial mixture to the separately registered timing, location and length challenges. Leave all active inputs and solvers unchanged. Independent outfall and pump data remain necessary before inferring a true contact rate.

## Limitations

The location of an instrument does not determine mixing time or the position of every contributing outfall. All timing and demand tests remain conditional.

## Reproduction

Use tp_feedback.py check, then tp_feedback.py CASE ARM for aug19, oct03, nov02 in arm order mzero, mterminal, mstir, msplit. Use tp_disjoint.py with the same arms for sep03, oct18 and nov19. The disjoint routing check is the only implementation difference. Run tp_feedback.py score tp-fb-early aug19 oct03 nov02 and tp_disjoint.py score tp-fb-complete aug19 oct03 nov02 sep03 oct18 nov19.

The positive partial mixture continues in the terminal-check study with its own predeclared challenges.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The September identity control stopped at the normal initialized river split. Registered the disjoint-route verification before retrying. Any shared port, cell or node remains prohibited.
- 2026-12-29 · Completed the fixed-clock experiment and retained the failed full-mixing limits. Registered the doubled-clock follow-up separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-feedback-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-terminal-feedback-20261229.json)
