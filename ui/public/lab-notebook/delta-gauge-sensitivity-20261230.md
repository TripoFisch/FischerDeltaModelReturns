# How much could a thermometer change the apparent forecast ranking?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-sensitivity-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing the comparison by one clock tick or removing the largest misses did not account for the small lead of a held reading. A hypothetical common shift of −0.15°C in the thermometer values would reverse that ranking.

## Question

Could a small common temperature offset, an isolated excursion or a quarter-hour mismatch change the result?

## Method

Keep forecasts fixed, perturb the comparison, and account for an offset shared by the held reading and the observation.

## Measured

Changes of ranking, matched sample counts and hypothetical offsets at the six thermometers.

## Results

On 50,345 matched readings across 39 gauge and start pairs, holding the previous temperature scored 0.847°C. The local weekly humidity and cloud cycle with forecast temperature and wind (L) scored 0.871°C. The original missing-weather fallback scored 1.015°C. None of the six verification thermometers supply a water boundary.

At 50,268 shared interior times, moving the modeled clock forward or backward by 15 minutes changed the mean L error by less than 0.0002°C. Median smoothing changed 4,213 verification values, at most 0.611°C, and the results remained 0.846°C for holding and 0.871°C for L. Removing the largest L miss in every eligible gauge run left 0.846°C versus 0.870°C.

No common offset up to 0.10°C in either direction reversed the comparison. The first reversal on the 0.01°C grid required subtracting 0.15°C from the station values including the prior reading. L remained ahead of the fallback across the full ±0.50°C grid even with different persistent offsets by station.

Across hypothetical independent station offsets the L error minus the held error ranged from −0.155 to +0.368°C. These extrema deliberately choose the least and most favorable offsets. They are not probabilities or bounds on hardware accuracy.

## Physics

A persistent instrument offset affects the starting and later readings together. It cancels in the held temperature error. A modeled channel mean can differ from a point thermometer even when the instrument is working.

## Prediction

Holding retains a small advantage under the prespecified timing and isolated-reading checks. Calibration or spatial representativeness could still matter. An actual sensor offset was not measured.

## Decision

Keep the unedited station comparison and the separate persistence result. Seek independent instrument and channel-location checks before interpreting a margin of a few hundredths of a degree.

## Limitations

The offset grid is a hypothetical stress test. It is not a calibration specification. Abrupt drift, intermittent fouling, inlet gauge errors and vertical sampling were not simulated.

All 39 starting readings lacked confirmed retrieval by issue in the frozen verification store. These are retrospective controls. No particular gauge is diagnosed as faulty.

The size of a temperature error alone cannot establish a change in fish response or habitat quality.

## Reproduction

Rebuild the private output arrays from delta-sky-local and delta-sky-transfer under coastal and transfer respectively. Include the thermal memory, travel heat and sky heat modules on the Python import path. Run offsets.py with the parent output folder and frozen measurement database.

The archived comparison is checked for every station, earlier reading, full sample count and error before applying any hypothetical change. The offsets are added to observations, including the prior thermometer value.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the unedited station comparison and the separate persistence result. Seek independent instrument and channel-location checks before interpreting a margin of a few hundredths of a degree.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-sensitivity-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-gauge-sensitivity-20261230.json)
