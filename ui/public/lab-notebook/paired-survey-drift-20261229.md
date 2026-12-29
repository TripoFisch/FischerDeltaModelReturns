# What if the direction sensor moves after launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-drift-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The average probability advantage survived ten-degree heading changes after launch, even under the least favourable reading at each time.

## Question

Does the signed probability advantage survive a change in measured heading after the forecast has already been made?

## Method

Leave the forecasts at the original axis and compare with the observed profile rotated ten degrees either way or left alone. Bound the regret against each control using the minimum and maximum loss difference across these three views on each common time. Also test the narrower inner-bin reading on the supported subset, keeping the predictor unchanged.

## Measured

Use the signed three-outcome 2 cm/s Brier difference for paired errors minus the original local frequency or the direct turning estimate. Negative favours paired. Require a negative mean in the Bay and the other campaigns for every fixed perturbation and each history-preserving omission. For a stronger guarantee require that even the upper bound, maximizing the difference separately for each eligible observation, is negative. Report counts of potentially changed classifications, worst loss and each group separately. Do not erase a reading or redefine the primary score.

## Results

Of 10,080 Bay profiles, 169 could change their classification with a heading change. The other sites had 113 such profiles out of 20,153. We kept every profile in the test.

When each reading took the most unfavourable of three headings, the paired forecast still lowered probability error against local frequency by 0.005749 in the Bay and 0.000389 elsewhere. The corresponding advantages over the direct estimate were 0.015239 and 0.002223. At the Charles River entrance alone the worst heading choices increased error by 0.000373 against frequency.

At six instruments, removing extra outer bins could change 109 of 20,160 classifications. The smallest possible group gains over historical frequency under that choice were 0.005559 and 0.001283.

## Physics

Moving the observed axis mixes some transverse current into the measured speed along the channel. At low speeds even a small change can move a layer across the threshold.

## Prediction

An adversarial change at each time is stronger than a single heading offset. The result supports the regional comparison while retaining individual losses.

## Decision

Keep heading sensitivity separate from the effect of fitting a different axis from the start. These tests do not justify dropping any observations.

## Limitations

Exploratory measurement support audit after verification of the nine new deployments. Keep the originally sealed predictions and all their controls. Neither an axis change nor moving a sample by one reading is an instrument specification or evidence of an actual fault. Keep the original targets as the primary benchmark. No new retrieval, fitted weights or public model change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-drift-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-drift-20261229.json)
