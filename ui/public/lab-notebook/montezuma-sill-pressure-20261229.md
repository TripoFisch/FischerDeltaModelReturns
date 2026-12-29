# Can a moving stream and a partly submerged sill explain the Dutch splits?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-pressure-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Directing exchange toward the downstream nose cut average share error from 8.87 to 4.93 points. It still moved far too much water over the high sill. Penalizing the entire incoming current failed when the crest submerged.

## Question

How much does each geometric or velocity-head constraint improve the division of flow under two water levels?

## Method

Hold flow and depth by regime. Compare friction-only channels with kinetic losses across wet faces, an upstream-velocity penalty and an exchange path directed toward the end of the sill. Repeat with the opposite orientation, measured and nominal heights, crest exchange disabled and geometry brackets.

## Measured

Eight estimated outlet shares, their published closure ranges and their contrast between low and high water.

## Results

Friction alone predicted 28.63% in every low-flow case and 27.94% at high flow. The full wet-area calculation averaged 8.36 points of error and recovered only 6% of the observed low-flow contrast. Charging a full incoming velocity head gave 8.87 points overall and 11.24 points in high water.

The directional calculation gave low shares of 24.85%, 19.43%, 24.01% and 18.14%. Measurements gave 24.03%, 11.06%, 12.92% and 2.40%. It captured just 31% of the measured A1 to D1 drop. Using design heights raised that to 51%, short of the 75% requirement.

All four high-water directional estimates entered the authors’ plotted ranges. Blocking the path over the dam reduced that to two. Narrowing the side channel by 0.10 m left three. The directional method passed five of eight ranges overall, equal to the unmodified friction control.

All computations closed to 1e−10 m³/s. Doubling the strip count moved shares by less than 0.001 point. No method passed the combined screen under any of the 20 settings.

## Physics

Direction and the path over the dam affect partition. A projected area alone cannot represent the large drop in low-water exchange, and upstream velocity cannot be charged as a full loss in every diversion.

## Prediction

The best reduced case improved mean error but failed the dominant contrast. These are exploratory equations checked against known laboratory values. No field forecasts were evaluated.

## Decision

Reject the reduced formulas as general closures. Test the actual two-dimensional block with the side passage, both water regimes and a resolved divider.

## Limitations

Diagnostic equations, published targets already visible, uncertain common tail and simplified mobile bed. A scale flume tests physical behavior only.

## Reproduction

Run python -Bu sill_pressure.py beside sill-observations.json and the shared marsh.py. Keep all twenty geometry and sensitivity groups.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Tested four closures under twenty prescribed source and geometry assumptions. No path passed all gates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-pressure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-sill-pressure-20261229.json)
