# Can isolated deep water amplify waves in a shallower basin?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-wave-remote-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A hydraulically isolated deeper cell caused unforced waves to amplify under the original explicit solver. Equal time steps removed this failure in both basin sizes.

## Question

Does the solver's global depth limit introduce a numerical dependence between hydraulically disconnected sites?

## Method

Keep the wave and the actual depth fixed. Add an isolated quiescent cell that only changes the common upper time limit. Compare the original kernel and three controls in two basin sizes.

## Measured

Quadratic energy, mode projection, separate volume closure, deep-cell exchange and long-period discrepancy.

## Results

In 9.68 cm of water, adding one isolated cell with a depth of about 12.4 cm changed only the common time limit. The test wave gained 37,826 times its starting energy over 60 cycles at 100 ms. Removing the extra cell kept the peak below 3.35 times initial energy.

The primary wave repeated in 24 × 24 and 48 × 48 basins at all three amplitudes, with gains from 37,819 to 38,537. Splitting the remaining time evenly kept every primary case below 1.85.

The original rule exceeded the hundredfold limit 27 times in 121 tests, and the halved Courant limit did so three times. Neither equal-step candidate failed. The independent calculation classified all 484 tests correctly. In 14 original runs, peak energy differed by over 2% from the linear prediction as oscillations grew.

There was zero motion at the remote cell. The depth remained positive and relative volume error below 2.1 × 10⁻¹⁴. A separate 48-case native repetition reproduced the classification. The maximum first-crossing period discrepancy was 2.06% in the original tests.

The new Rust test failed on the unchanged solver with the other 12 tests passing. The isolated equal-step patch passed all 13 tests.

## Physics

A deeper cell constrains the whole block. Repeating unequal substeps can feed a resonant wave in another part of that block without any flow between them. The mechanism affects the explicit solver. The semi-implicit path is separate.

## Prediction

No observed water levels or salinity values were used. These results say nothing about release forecast skill or how often real grids excite these modes.

## Decision

Keep the small regression and isolated equal-step proposal. Challenge it under connected and damped conditions and verify the production path before considering adoption.

## Limitations

Manufactured waves and reduced geometry cannot predict a marsh improvement.

## Reproduction

After building the four isolated solver copies as before, run python -Bu wave_remote.py build, python -Bu wave_remote.py scan, then python -Bu wave_remote.py repeat. The repeat runs only the primary and no-cell modes in both sizes at all amplitudes.

Run python -Bu wave_remote_test.py to regenerate the test-only patch and run it against both private kernel copies. The original must fail only this regression for the reproducer to succeed.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Replicated the original explicit-method failure independently of any exchange across the rock barrier. Isolated Rust test now reproduces it.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-wave-remote-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-wave-remote-20261229.json)
