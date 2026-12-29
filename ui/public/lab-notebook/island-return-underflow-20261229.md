# Why did one October source label just cross zero?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/island-return-underflow-20261229.html) · Delta water sources · 2026-12-29 · completed

The October 18 source pulse reproduced one negative reading at the very edge of floating-point precision. Equivalent units restored nonnegative values without any measurable difference in concentration.

## Question

Does changing concentration units change any observable result?

## Method

Repeat the earlier label with two equivalent unit conventions and compare every sample after conversion.

## Measured

Negative values, largest differences at the same timestamps and block mass residuals.

## Results

Repeating the original pulse gave the same sampled array byte for byte. One of 88,704 entries was negative. The SJG label at 17:00 UTC on October 11 reached −1 × 10⁻³²³ µS/cm during the earlier seven days.

Both alternate units gave zero negative entries. Converting from mS/cm changed individual values by at most 1.59 × 10⁻⁹ µS/cm. Scaling by a power of two changed them by at most 9.75 × 10⁻⁹ µS/cm.

All three runs closed the scalar budget to within 6.64 × 10⁻⁹ of the input. Both comparisons passed the registered 10⁻⁶ tolerances.

## Physics

The sign change at one subnormal value is consistent with numerical roundoff. No material change to downstream transport appeared at either scale.

## Prediction

This repeat tests numerical sensitivity on one case. It provides no new field verification.

## Decision

Keep the original October 18 failure and exclude it from the earlier transport average. Keep the released solver and all eligibility rules unchanged.

## Limitations

Floating-point behavior can differ by platform and compiler. The original strict positivity failure stays visible.

## Reproduction

Run the accompanying source study scripts from the guide against trusted experimental histories. Verify the compact evidence independently.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Repeated the original run at three scales with unchanged water and clocks. Compared all samples in common units.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/island-return-underflow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/island-return-underflow-20261229.json)
