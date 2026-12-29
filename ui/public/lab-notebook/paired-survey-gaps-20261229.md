# Could a one-reading shift or losing a single day reverse the result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-gaps-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

No single missing day reversed the probability comparison. A different clock shift at every reading could do so.

## Question

Do small errors in matching the instrument clock or a missing day change the probability comparison?

## Method

Keep the forecast at its original clock. Match targets from the observed six-minute schedule one position either side. Use only interior observations with both neighbours present, no gap over seven minutes, and preserve the exact minute stamps of the forecast. Evaluate early, on-time and late measurements on that same support. On the original observations also omit each 24-hour block in turn at all stations. Bound independently varying time shifts as in the direction experiment.

## Measured

Use the signed three-outcome 2 cm/s Brier difference for paired errors minus the original local frequency or the direct turning estimate. Negative favours paired. Require a negative mean in the Bay and the other campaigns for every fixed perturbation and each history-preserving omission. For a stronger guarantee require that even the upper bound, maximizing the difference separately for each eligible observation, is negative. Report counts of potentially changed classifications, worst loss and each group separately. Do not erase a reading or redefine the primary score.

## Results

A shift by one neighbouring observation could change 392 of 10,074 classifications in the Bay and 410 of 20,125 elsewhere. Using the earlier or the later reading consistently preserved the average lead against both controls.

For a different adverse choice at every time, the Bay probability loss exceeded local frequency by up to 0.001146. The outside group lost up to 0.001308 against local frequency and 0.000756 against direct calls. At Deer Island Light, the extreme change cost up to 0.005956 against direct calls.

Leaving out one entire forecast day at a time kept the reduction against historical frequency between 0.008388 and 0.010015 in the Bay, and between 0.001246 and 0.001503 elsewhere. The minimum gains against direct calls were 0.020244 and 0.003846.

## Physics

Opposition can begin or end within one six-minute interval. A genuine rapid change and a timing error can both produce a large difference between neighbours.

## Prediction

The advantage holds for common clock shifts and single-day outages. The stronger bound for arbitrary timing errors fails. No measured time was changed in the primary score.

## Decision

Retain the original timestamps and flag the sensitivity. Check independent time and quality metadata before attributing an isolated disagreement to an instrument.

## Limitations

Exploratory measurement support audit after verification of the nine new deployments. Keep the originally sealed predictions and all their controls. Neither an axis change nor moving a sample by one reading is an instrument specification or evidence of an actual fault. Keep the original targets as the primary benchmark. No new retrieval, fitted weights or public model change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-gaps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-gaps-20261229.json)
