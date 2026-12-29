# Can we flag a sustained opposing current in the coming hour?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-hour-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Sustained hourly opposition was easier to forecast in aggregate. Two stations lost more than 5% against their own event frequency.

## Question

Instantaneous forecasts often miss an opposing current. Does a path that retains the evolution of the two currents help?

## Method

Treat the full hour as a prediction issued at the original launch. Use the same signed turning estimates at the start of every six-minute slot. Form all complete ten-reading paths of paired residuals from the final prelaunch week at six-minute spacing. Add each path to each future hour. Compare the resulting outcomes with the measured prelaunch hourly rate, direct turning forecast, interaction fit, joint tide estimate and no opposition. Do not move a path to match the test tide. Report five days, the last day and fourteen days where supported.

## Measured

Keep 2 cm/s in each layer for at least two consecutive readings in opposite directions. Use the first qualifying pair in each fixed UTC hour and preserve both directions and neither. Use all ten valid six-minute slots in an hour, otherwise omit the entire hour. Require 80% of hours per station, report every failure. Require a lower three-way probability error than both historical frequency and point calls for the Bay and the other sites, with no station worse by over 5% than the past rate. For any warning claim require at least as many signed hits with no extra false calls in both groups. A wrong direction counts as false and misses the correct direction. No promotion.

## Results

Only complete hours counted. We scored 1,008 in the Bay and 2,007 elsewhere, with 72 and 51 sustained events respectively.

The sequence forecast scored 0.078970 against 0.130323 for historical frequency and 0.113095 for direct calls in the Bay. The corresponding scores elsewhere were 0.043756, 0.048859 and 0.052696. Losses against history reached 10.24% at Hilton Railroad Bridge and 6.06% at the Charles River entrance.

Bay errors improved over history at five days and day 14. Outside the Bay the first five days improved from 0.048577 to 0.044074, but day 14 worsened from 0.015477 to 0.018237. The most likely class identified 17 of 72 Bay events and none of 51 elsewhere.

## Physics

An hour containing a sustained reversal tolerates some uncertainty in its exact start. A longer interval also changes the frequency and the observations needed.

## Prediction

The group mean improved, but the site limit and the warning requirement both failed. This question was chosen after seeing the earlier time-step results.

## Decision

Reject the automatic hourly alert. Preserve its probabilities for a matched-count ranking experiment.

## Limitations

Development replay on the nine already scored instruments. Use only historical paired errors, history profiles and sealed point predictions as inputs. Derive the target from the measured profiles only during scoring. This is a new hourly question, not a replacement for the six-minute result. Threshold and support are diagnostic, without independent evidence of gauge accuracy, warning costs or an operational forecast. No further retrieval, no use of the reserved experiments.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-hour-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-hour-20261229.json)
