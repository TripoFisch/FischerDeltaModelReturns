# Does a shortened final acoustic step change the division of water?

Registered 29 December 2026 UTC after [isolating the grid](sill-block-plan.md).
The explicit pressure scheme gives a dramatically different A1
and expansion solution at a host interval of 0.1 s than at
0.025 s. It normally takes almost three substeps per 0.1 s.
The last is often much shorter. The semi-implicit branch does
not use the same substep sequence. Test whether unequal steps
matter independently of the upper time limit.

## Diagnostic and controls

Use the same source, external forcing, private harness and
[reduced Dutch fixtures](sill-grid-plan.md). Compare the explicit
kernel unchanged, a change to equalize the remaining steps and
a change that simply halves the maximum Courant number. Also
combine both. With time r left and the explicit acoustic bound b,
the equalized step is r/ceil(r/b). Recompute the bound every step.
It must not increase the existing local limit. Keep the original
semi-implicit path untouched. Keep all source changes in isolated
guest scratch. Retain source hashes, minimal patches, build
commands and all outcomes.

Use all four directly imposed-level fixtures at the 0.1 s host
step and the original resting and full-width controls. Repeat A1
and the sudden expansion at 0.025 s, where the original explicit
step needs no subdivision. Add direct, unmodified explicit controls
at 1/12, 1/15, 1/20 and 1/30 s. Compare the same equalized steps
at those host intervals. Preserve the original 30 s ramp sampling,
so input timing differs slightly between host intervals but not
within a pair. At 0.1 s also repeat the weighted grouped and
weighted per-face exchange at A1 and on the sudden expansion.
Include the original semi-implicit results and repeat a
semi-implicit A1 control with the instrumented kernel. Do not
extend the time past 960 s to rescue a failed control. Never
choose settings using any measured Dutch split.

## Linear mechanism

On the same C-grid, ignore advection and dissipation and linearize
at constant depth. A Fourier mode has angular frequency

    omega = 2 sqrt(g h)/dx sqrt(sin²(kx/2)+sin²(ky/2)).

For velocity updated first and elevation from the new velocity,
define a = omega delta_t. In equal-norm coordinates the map is

    ( 1 - a²   -a )
    ( a         1 ).

Multiply in the actual order for one host interval. The determinant
is one. Spectral radius above one for the cycle signals growth,
even if every step alone is stable. Sweep the resolvable range
at the imposed depth, 5% either side and 20% higher. Test speed
bounds 0, 0.13, 0.20 and 0.30 m/s in the step limiter only. Also
scan host intervals 0.01 to 0.20 s at 0.001 s increments at nominal
depth and 0.13 m/s. Use equal, original, reduced-limit and combined
variants. Resolve at least 2000 frequencies per curve. Mark growth
only for radius above 1.000001. Compare using the analytical trace
and a direct eigenvalue check. When no linear growth occurs at the
primary configuration, do not call resonance an established cause.

## Decision

Use the original checks for steadiness, reverse flow, fluid
budget, nonnegative depth and equivalent rectangle. Require
unchanged results with semi-implicit A1, resting water and
all no-subdivision comparisons. For a step-size candidate
require A1, D1 and expansion all steady and a split within
one share point of the direct semi-implicit 0.1 s comparison,
as well as cross-interval movement under one point. Report
secondary and weighted discrepancies rather than treating
another method as truth. Require energy and measured field
validation separately. If no method qualifies, isolate
pressure and velocity damping and the outlet-wave treatment
as separate hypotheses. These are laboratory error checks
only, no Bay forecast, operational driver, private period or
new field response is involved.
