# Does the retained-water result survive the real operation clock?

29 December 2026 UTC after the [quarter-hour test](terminal-plan.md).
At a fixed extent of 58.77 m the mixed pocket reduced primary Tom
Paine conductivity error from 472 to 438 µS/cm using the final
node sample in each quarter hour. The equal-turnover result was
much smaller with the softer withdrawal response. That raises
a timing concern. There are three water and pump decisions per
analysis interval, and the model can switch in just one step.
Replacing all incoming concentrations by the latest value could
smooth the wrong signal.

Use the same six 2026 development starts and October, August,
September, high water and supplemental November distinctions.
Obey all original timestamps, historical forcing and observation
rules including no holding comparator at the recovered station.
No protected observations or change to the input forecasts. Use
the original water, correcting no control and changing no
transport operation. The primary calculation must reproduce
every original station time and predicted value, including first
cell and node samples and Western Delta verification, to within
0.00001 µS/cm before inspection. Independently integrate actual
five-minute terminal flows from both directions. Include the
weighted node concentration over each transport substep. The
node must have precisely the expected connections. Reject nonfinite
values, negative water or concentration, unmatched counts,
reservoir imbalance, or untraceable warm-up state.

## Paired hypotheses

Use the [mapped extent](tp-map.md), both length controls and both the
legacy and physical platform locations as before. First compare an
unaltered 300 s point signal with the same signal reconstructed in
a single 900 s operation. The latter must reproduce the earlier
calculation. Then evaluate the following experiments with identical
timing and initial water.

* Mix each real step using the endpoint node and the actual incoming
  volume. Also use the 300-second **time integral** of junction EC
  divided by its duration to represent mixing during the step.
  Compare the directional incoming mixture from that step with the
  original 900 s directional hypothesis. Keep the absolute channel
  volume sweep as an alternative, never a second source of water.
* Use the frozen initial water and zero-residence effects as controls.
  Test the opposite volume limit, replacing the fixed head water
  with its fraction of the simulated first-cell volume on each
  step. If volume rises fill only the increment with first-cell
  water. If it falls release the decrement at pocket concentration.
  Keep an equal-volume exchange after this geometric adjustment.
  Count every inlet and outlet and check the mass left at the end.
* Separate slow signal processing from physical turnover. Compare
  an unweighted average over the three modeled node samples ending
  at each reading. Add a causal 900 s exponential average, no
  downstream or future information. Neither counts as a physical
  model. Report these controls even if better than exchange.
* Distinguish the mobilized terminal water from the channel-wide
  tracer. This study is a diagnostic of observation support and
  cannot change downstream mass or flow. Preserve the earliest
  released initialization in all tests. Do not fit residence times,
  data quality weights, start dates or trigger thresholds.

Require the positive signs at both locations on at least three
primary dates, whole-window gain overall, no >5% lead harm or
new holding loss and no material reversal after hourly sampling,
single-pair removal and the prior instrument scale stress. Report
the supplement separately. No promotion from model-only turnover.
Require an advantage over both timing controls to support an
interpretation beyond smoothing. If the robust controls fail,
do not advertise the quarter-hour diagnostic as an improvement
in transport.
