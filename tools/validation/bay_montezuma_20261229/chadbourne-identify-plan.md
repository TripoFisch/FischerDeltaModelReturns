# Why did an equivalent branch move a distant station by 319 µS/cm?

Registered 29 December 2026 UTC after [the first control](chadbourne-flow-plan.md).
No post-issue data fitting, competitors, protected years, additional observations or
operational changes. Use the previous 2.1.3 local Sturgeon derivative with
conditional archived inputs, the unchanged inputs and hourly coverage defined in
the [gate study](gate-replay-plan.md), and the [Western control](western-blind-plan.md).
Preserve forecast quarter hours. These are paired numerical comparisons only.

## Questions and diagnostics

Compare to the prior no-edit forecasts and symmetric split of channel 477.
First repeat the undivided channel with the same instrumentation. Inspect station
channel ID and location, point and aggregate salt inventory and hydraulic series
at the warm start, before and after the existing pre-issue update and through
lead time. Report where and when the differences enter. Inspect site metadata and
code paths for residual index dependence. Preserve all existing station names,
channel IDs, order, old node and pool indexing and observed inputs. Trace the
largest outlier (Tom Paine Slough near Pescadero) independently, including
reversals, low-volume or disconnected reaches, fixed inputs and withdrawals
if supported. Check other studies using the same topology edits for exposure.
A potential vulnerability alone does not invalidate a result.

## Controls

* October 3, 2026 08 UTC is the primary case. Compare archived control against
  a fresh reconstruction. Compare both with the original symmetric twin, inverted
  order of the widths, exact half widths and a negligible 0.2% dummy split.
  Maintain roughness and conserve combined section tables. When practicable add a
  truly disconnected or zero-flux dummy, or reorder an observationally immaterial
  extra column to test dependence on spacing alone.
* Split salt transport alone on an identical original water history. Use exact
  partition in floating point double precision and the archived precision as a
  challenge. Include a recombined control. Keep external sources, withdrawal
  locations and pool exchange fixed, and apply the original pre-issue initialization.
  Where supported run the opposite counterfactual with unsplit transport and
  recombined split water. The latter must preserve hydraulic budgets.
* Tighten the nonlinear iteration threshold by 100 and test a second 100-fold
  tightening when convergent. Compare like thresholds. Under frozen 477
  end-water levels, run an isolated two-node native channel versus its split
  at 300, 150 and 75 seconds. Preserve the original endpoint history and take
  linear substep samples. Check equivalent sections and branch ordering,
  initialization, pressure and flow conventions. Keep operational and original
  full-network cadence unchanged. If the original stepping formula does not
  partition friction, regularization or node exchange linearly, identify it
  independently of the analytical section check.
* Replicate the leading comparisons on August 19 and November 2, 2026 08 UTC
  across flow regimes before drawing a portability conclusion. Use remaining
  September 3 and October 18 08 UTC and November 19 12 UTC development windows
  where practical to check a proposed solution. Use the original 336 h or 332 h
  clocks. Only older histories already required by frozen controls may be read.
  Keep full station and numerical records. No claim of blind validation.

## Decision

Use the previous strict peak guards (0.1 µS/cm, 0.0001 ft, 0.01% normalized
peak flow), and also report 0.00001 µS/cm reproducibility. Retain water and
salt continuity within one part per million, nonnegative states and unchanged
forcing, identity, support and external values. A shortened, disconnected or
artificial control can identify a mechanism only. Isolating a numerical effect
does not justify waiving it. Stop any unsafe simulation. Any scientifically
meaningful change to a solver or island mechanism needs its own prior test.
No production switch.
