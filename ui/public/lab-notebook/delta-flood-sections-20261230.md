# Do surveyed widths account for measured changes in wet area?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-sections-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing wet width explains much of the measured area change, but the gauge and the surveyed sections do not behave like one fixed waterline.

## Question

At each of the two measured Woodland sections, does the change in wetted area match the integral of width over the change in local gauge level?

## Method

For each branch compare area changes with trapezoidal integration of measured top widths over local stage. Estimate a local effective bed for a rectangular channel and compare it with same-season, same-location and higher-quality controls.

## Measured

Report sign, spread and magnitude by branch, offsets and dates, including sensitivity to a ten-centimetre difference in stage and reported rounding.

## Results

Across 21 comparisons per path, integrating the two measured widths over the gauge change lowered mean absolute area discrepancy from 33.18 to 11.40 m² in the main channel and from 749.06 to 167.77 m² in the overflow.

Only one main and ten overflow comparisons met the fixed-section width and area bounds. Allowing printed rounding raised the counts to two and ten. Allowing an additional 10 cm in the height difference raised them to six and sixteen.

Only three comparisons per branch had the same known survey offset. None of those three in the main channel passed even with the 10 cm allowance. Two did in the overflow. Restricting the whole sample to Good or Fair pairs reduced the equivalent height residual to 5.5 cm in the main route and 4.8 cm in the overflow.

## Physics

A rising local water surface should submerge additional area at the wet width. Apparent area fell in three main-channel comparisons and two overflow comparisons. Different surveyed transects, local water-surface gradients, channel movement and field uncertainty can all break the gauge comparison.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Keep the integrated-width diagnostic. Do not treat the measured gauge level as a common, precisely aligned hydraulic surface across these surveys.

## Limitations

The 21 combinations reuse just seven observations in four flood seasons. Three observations were rated Good or Fair. The transmitted digits and 10 cm sensitivity are illustrative checks, not sensor accuracy estimates.

The test keeps the ordering of measured levels fixed. Opposite ordering of very close true stages is possible. Gauge level is not an absolute terrain elevation.

## Reproduction

Use the offline steps in tools/validation/delta_flood_sections_20261230/README.md. The replay requires the previously checked Woodland source responses and one-metre terrain cache. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after reviewing the earlier collision and geometry records. No new closure or transfer results inspected.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-sections-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-sections-20261230.json)
