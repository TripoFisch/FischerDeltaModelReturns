# Can a temperature screen distinguish a bad reading from a real front?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-instrument-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A large temperature step often persisted into the following readings. Suppressing unusual steps made 60 of 73 flagged predictions worse on the unaltered series.

## Question

What does a causal screen gain on isolated errors and lose when a change in the river persists?

## Method

Scan the observed quarter hours in order, then stress each latest reading and separately change the future targets with it. Keep all original observations.

## Measured

Short-horizon continuity, false changes to predictions, simulated isolated errors and sustained fronts.

## Results

49,167 of 56,022 potential short predictions had sufficient history, a current reading and two following targets. The screen flagged 73 changes. No measurement was removed.

Against the mean of the next two readings, the latest observation scored 0.0585 °C, the selective screen 0.0609, the four-reading median 0.0820 and the capped step 0.0592. On just the flagged cases pooled error rose from 0.437 to 0.748 °C with screening.

When one degree was added or removed from the latest sample alone, the screen reduced the worse of the two average errors from 1.003 to 0.080 °C. For the smaller 0.3 °C isolated change, the median worked better than the screen.

Making the one-degree change persist through both targets reversed the result. Holding was within 0.059 °C on average while screening missed by about one degree. The worst station and lead comparison on the original data rose by 18% under screening.

## Physics

A single thermometer cannot immediately distinguish an isolated bad sample from the first sample of a real water change. A persistent bias in the instrument can also mimic a front.

## Prediction

All three filters failed on the original readings. The synthetic isolated-spike success does not justify rejecting real measurements.

## Decision

Preserve the original readings. Test delayed corroboration from other observations before assigning any quality label.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

Artificial steps are stress cases. No fault prevalence, measurement accuracy or cause of a field event is inferred. Overlapping short-term targets are correlated.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Preserve the original readings. Test delayed corroboration from other observations before assigning any quality label.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-instrument-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-transfer-instrument-20261230.json)
