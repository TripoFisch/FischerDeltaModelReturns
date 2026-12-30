# How much does the river actually widen and narrow between forks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-planform-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Measured bank widths support a three-resolution test on 17 of 27 channels. Miner Slough has a strong narrowing signal, but the inferred loss is sensitive to spacing.

## Question

Do the mapped banks along the slough routes imply abrupt cross-section changes that the reach-averaged flow misses, and where are such estimates defensible?

## Method

Freeze the original regional bank polygon, hydraulic axes and archived effective widths and depths of the three meter starts. Examine every channel 375 to 390, plus flows through 418 to 423 as main-stem controls. Include Turner, Holland, Middle and Old River control channels 172,117,144,106,90. No different station selection after outcomes. Recover the contiguous wetted chord containing the directed axis at regular intervals of 0.5, 1 and 2 nominal top widths. Use only within-reach chords at least one nominal width away from a junction. Locate the chord by intersection with the connected mapped water through the axis. Flag absent, broad or clipped chords rather than silently borrowing another waterway.

A reach needs at least five valid interior samples with at least 90% support, median width between 0.5 and 2 times the replay mean and each retained width between 0.4 and 2.5 times the median. Report reasons for omission. Compare signed sudden-expansion loss proxies as the sum of squares of positive normalized velocity drops along the sampled river, with velocity inversely proportional to width, depth fixed. Normalize by the harmonic mean so mean relative velocity is one. Reverse the full profile for negative flow. Bound the interpretation as a sudden expansion sensitivity. Do not add an adjustable multiplier or claim bathymetric validation.

Verify against hand-built constant-width, expansion, contraction and side-channel shapes. Test convergence across spatial samples and score no simulated outcome until the mechanism is separately registered.

## Measured

Widths in metres, supported lengths, loss coefficients in both directions and consistency between resolutions.

## Results

Eleven of 16 slough reaches qualified at every spacing. Five of six Sacramento controls and one of five other controls qualified. Short channels, gaps and extreme widths account for the remaining exclusions.

At Miner channel 388, the forward and reverse sudden-expansion coefficients were 0.666 and 0.985 at half-width intervals, 0.718 and 1.115 at one width, and 0.282 and 0.681 at two widths. The direction persists while the magnitude changes substantially.

At Sutter 379 the coarse profile failed support. The forward and reverse order even swapped between the finer grids. At Steamboat 383 the order also changed with spacing. No loss coefficient was selected by station fit.

## Physics

For the same discharge in shallower or narrower sections the water moves faster. A broadening can dissipate momentum. These calculations measure the sensitivity to horizontal width assuming fixed depth.

## Prediction

These are development tests with historical conditions. There is no new forecast or head-to-head model result.

## Decision

Use only the all-spacing intersection in a separate pressure study. Preserve the excluded channels and test directional reversal as a control.

## Limitations

Mapped edges do not determine water depth, bridge piers or hydraulic losses. A smooth expansion has less separation than the sudden limit.

## Reproduction

Use the calculation and comparison commands in tools/validation/slough_planform_20261230/README.md.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Both bank surveys agreed byte for byte. Hand-built contractions, expansions, disconnected water and clipped chords passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-planform-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-planform-20261230.json)
