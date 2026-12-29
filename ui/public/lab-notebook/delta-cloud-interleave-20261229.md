# What produced the gain with implicit diffusion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-interleave-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Advection timing accounted for nearly all of the apparent advantage of implicit dispersion.

## Question

Changing the diffusion clock also changes the number of times the model moves water across a junction. Fewer updates can alter upstream transport.

## Method

Run the same release kernel with explicit and implicit dispersion, then retain the explicit stability clock in the implicit run. Compare against a repeat with a twofold finer advection clock in both. Keep shoreline, coefficients, fluxes, starting water and gauge alignment unchanged. Reproduce both endpoints exactly. Compute maximum and total internal steps and the changes by phase and site.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The explicit method used 240,048 internal updates and averaged 433.925 µS/cm. The regular implicit version used 46,664 at 431.895. With the original 240,048 updates the implicit value was 433.933.

Doubling the aligned update counts gave 434.167 and 434.171. Both original control arrays matched their prior calculations exactly.

## Physics

Fewer advection steps change mixing by the flux limiter. Implicit exchange alone cannot explain the observed improvement.

## Prediction

Step counts are not wall-clock speedups because the banded linear solve adds work.

## Decision

Keep the clock-matched pair and test intermediate weights. Do not label this a physical diffusion gain.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-interleave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-interleave-20261229.json)
