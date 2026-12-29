# Check whether a bend cost depends on where the survey starts and stops

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-scales-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The bends are visible. None of the 14 reaches gave a single stable cost when survey distance, starting point and wet support changed.

## Question

Do the same wet turns remain visible when the distance used to measure curvature changes from half a channel width to twice the width?

## Method

Check each mapped center and connecting segment against the water surface and nearby routes. Vary averaging distance and offset, preserving dry or unsupported gaps.

## Measured

Supported length and turns, direction change, angle loss and a resolution-adjusted curvature estimate.

## Results

All seven prior calculations reproduced at their original spacing before screening. On 513 the four-start mean of the normalized curvature cost fell from 7.14 at half a width to 1.14 at two widths. Even keeping the smoothing length fixed, the spread exceeded the five-scale mean by 18%.

Water alone does not settle it. On 474 every turn retained both wet segments at all five spacings, but the normalized cost ranged from 0.88 to 0.27. On 470 the least complete offset still had at least 85% support. On 522 that minimum was 92%.

The narrow crossings are harder to trace. The model width on 477 was 32 m against 20 m at the median mapped transect. Worst-offset support fell from 77% to 11%. Only 65 m was common to every spacing and offset. On 476 the model width was 17 m and the minimum support fell from 68% to 56%. The 10 m bed grid barely resolves the width there.

On 462 one two-width offset lost every supported turn and no length was shared across all five spacings. These lost segments cannot be treated as straight, zero-cost water.

## Physics

The screen detects map shortcuts and sparse resolution. Even turns with continuous support show strong spacing dependence. A curve drawn on the map does not independently measure resistance.

## Prediction

No forecasts or pressure measurements entered this geometry check. The previous bend simulations remain sensitivity tests.

## Decision

Withhold all fourteen coefficients from routine use. Test a continuous, wet-path treatment of turn history and an independent pressure response before attributing loss to bends.

## Limitations

A 10 m bed survey and representative water levels cannot confirm active currents in a flooded margin. No pressure measurement or flow target was used.

## Reproduction

Run python -Bu bend_scales.py with the prior RESEARCH input and source paths. The original replay import exceeded the restricted helper memory. The final script reads the same input axes directly and permits omitted width labels on unrelated features. All seven prior losses must agree before reporting the screened alternatives.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked 14 reaches at five spacings, four offsets, three water levels and two smoothing conventions. No cost cleared the geometry screen.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-scales-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-bend-scales-20261229.json)
