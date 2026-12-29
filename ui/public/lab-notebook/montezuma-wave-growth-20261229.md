# Can unforced water gain energy from the clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-wave-growth-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The closed basin confirmed the narrow instability in a deliberate smaller-step control. The unmodified kernel stayed below the failure limit across these 155 tests.

## Question

In a closed basin, does the nonlinear model amplify the same waves as the independent linear calculation?

## Method

Run isolated reflected standing waves over all registered intervals with no inflow, roughness or applied stress. Compare four time-step rules against independent linear predictions and existing tests.

## Measured

Energy gain, mode amplitude, water closure, stable controls and amplitude sensitivity.

## Results

The analytical calculation predicted all 620 primary outcomes correctly. One exceeded the hundredfold energy limit. The half-Courant control at 110 ms and mode (23,23) gained 119.55 times its initial energy, against 119.56 predicted.

All three starting amplitudes reproduced the failure, from 119.35 to 119.56. The adjoining 105 and 115 ms trials were below the limit. With 110 ms and the same wave the original kernel stayed below 1.08, and both equal-step candidates stayed below 1.88.

Peak gains over the complete original, equal-step and combined scans were 3.34, 3.20 and 1.52. The largest long-wave first-crossing period discrepancy was 2.10%. The largest relative water error was below 2.1 × 10⁻¹⁴.

All 12 existing grid tests passed in each of the original and equal-step builds. The focused 36-run reproduction also passed.

## Physics

A tighter upper bound can move a standing mode into a growth band when a clipped last step recurs. This does not yet demonstrate growth in the unmodified kernel with uniform depth and no background current.

## Prediction

A numerical consistency check only. This is independent of field measurements or holdout scores.

## Decision

Retain the focused regression. Test the original kernel when quiet deeper water controls the global wave step. Keep deployed settings unchanged.

## Limitations

These manufactured initial conditions test consistency, not the measured Dutch split or any ecological forecast.

## Reproduction

With all four isolated kernel copies present, run python -Bu wave_growth.py build, then python -Bu wave_growth.py run and python -Bu wave_growth_check.py. The last command requires only the previous builds and receipts.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Confirmed the smaller-limit failure at three independent amplitudes. Original closed-water results stayed bounded.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-wave-growth-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-wave-growth-20261229.json)
