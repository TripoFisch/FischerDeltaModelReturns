# Can the narrow boat-lock current explain the reading just beyond the gates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-lock-passage-20261229.html) · Suisun Marsh · 2026-12-29 · completed

At Roaring River the average in the first downstream cell matched the conductivity sensor better on all six starts. Three more detailed simulations of water passing through the lock fell short.

## Question

A monitor near a side passage can sample different water than a whole-channel average. Can the observed flow geometry explain that difference?

## Method

Reuse unchanged water and compare the legacy position and its mirror to the downstream cell, a mixed 100-foot volume, an area-concentrated passage and a reversible ten-part transport calculation.

## Measured

Check exact baseline agreement, inventory bounds, station errors in µS/cm, late-week response and robustness to sample and calibration uncertainty.

## Results

Mean RMSE across the six starts fell from 1,283 to 1,251 µS/cm using the cell average. Sampling the same distance across the gate with standard interpolation gave 1,276 µS/cm. Mean absolute error fell from 1,054 to 1,032 and second-week RMSE from 1,363 to 1,344 µS/cm.

The improvement survived dropping the most influential observation and both ±3% reading stress tests in each window. No supported time band lost more than 1.6% against either reference. The positive bias increased from 178 to 232 µS/cm. Only three starts beat holding the last reading, unchanged.

Mixed, narrow-passage and reversible ten-volume samples gave mean RMSE of 1,283–1,284 µS/cm. Each beat the original on two starts and the opposite point on one. All six controls reproduced the original broad predictions and the reversible train passed the inventory and direction checks.

## Physics

The downstream cell avoids mixing the sensor value with the common junction. This result is consistent with a gauge monitoring one side of the structure, though smoothing of unresolved tidal swings could also be responsible.

## Prediction

The change concerns one historical observation location and leaves transported salt and all other locations untouched. No live or independent forecast has been tested.

## Decision

Keep the first downstream cell as a research candidate pending independent evidence of the current probe position and sampling footprint. Reject the three added passage dynamics for now. Leave deployment unchanged.

## Limitations

The physical area estimate is historical, and the exact intake is unconfirmed. This is a separate point estimate without any feedback into the physical salt.

## Reproduction

After the six base runs in the replay guide, run python -Bu gate_pier.py with the same private warm starts as the control.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all six reference replays. Held the only passing sampling rule for field confirmation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-lock-passage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-lock-passage-20261229.json)
