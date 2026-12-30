# How sensitive is an image-derived drainage rate to subsidence and vertical datum?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-relief-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The inferred net loss from 21 March to 22 April is about 8.9 cubic metres per second. Alternative terrain and image thresholds give 4.83 to 11.96.

## Question

How much can historical changes in relief alter the net loss inferred from the March to May recession?

## Method

Use only the complete 21 March, 22 April, 8 May and 24 May observations. Apply the same level estimator on all supported cells for majority and 90 percent water. Treat the 0.75 ft station correction separately from ground elevation. Translate the full ground by plus and minus that amount as a numerical invariance control. Use the Delta literature as stress only. For forty years at 0.5 and 4 cm per year, restore 0.2 and 1.6 m uniformly, then test differential changes with each maximum applied to the low end, tapering linearly in elevation to zero at the highest ground, and the opposite orientation. These are alternate terrains, not probabilities or measured local rates.

## Measured

Report inferred levels and storage, equivalent rates per interval, and level relative to the lowest modern bank. Require rate invariance under uniform shifts within 1e-7 cubic metres per second and report the full differential sensitivity. Flag errors in the spatial interpretation on the checkerboard test, an altered crest decision, or reversal in the sign of the recession.

## Results

Shifting the whole terrain by the magnitude of the gauge correction in either direction left rates unchanged within 0.0000001 cubic metres per second. Uniform bed changes of 0.2 and 1.6 m also cancelled when the image-derived levels were refitted.

Changing relief unevenly altered the volume difference. Across the tested terrain and image combinations the March to April change kept the same sign. The highest equivalent March level stayed 0.832 m below the lowest modern bank.

The 22 April to 8 May range was 1.01 to 2.72 cubic metres per second, followed by much smaller apparent changes. The single-level interpretation failed its separate spatial check in May.

## Physics

A common vertical offset cannot change storage if the water surface moves with the terrain. Spatially unequal movement affects depth and volume.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Use the March to April sensitivity range to test future drainage mechanisms. Do not enter it as a pump schedule or add it to existing returns.

## Limitations

The range is a stress test. Published subsidence rates are regional and vary with soil. Neither the historic bed nor the local rate of subsidence is established.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Run relief.py with the same four fully covered scenes and inspect both image thresholds. The replay guide links the regional subsidence evidence.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-relief-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-relief-20261230.json)
