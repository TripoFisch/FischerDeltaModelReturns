# Follow a known flow through an open boundary

29 December 2026 UTC. In the [native laboratory mesh](sill-grid-plan.md)
and [paired time test](sill-step-plan.md) the 0.10 s explicit
network step gave a persistently low side fraction at A1, while
the native semi-implicit scheme did not. The two schemes agreed
on a uniform straight control. An expansion without a ridge
gave large oscillations on the explicit network. Shorter
network steps narrowed the A1 split from about twenty share
points to about 1.4 points. No claim about the cause is
supported by these comparisons alone.

This investigation concerns numerical consistency. Use the
release's horizontal 2D core unmodified in a private guest
scratch tree. Neither a score against the flume nor a field
forecast may be used to choose a numerical method. Retain
source hashes, exact build commands and all adverse checks.
Do not alter the shared build.

## Question

On entry, the network normally chooses the total supplied
flux. At exit, Flooded::predict advances the free surface
with an imposed level in a trial, and Flooded::advance
returns a time-weighted, net group discharge to each open
boundary. That loses the distribution of the individual
face discharges and may react to fluctuations more slowly
than explicit substeps. Reproduce and separate those changes.

* Run Grid::advance directly with a ramped flux input and
  prescribed tail levels on the same two branches. Also give
  every outlet face its own equal level. The same bed and
  heads must not depend on this grouping. This directly
  imposed level is the control. Do not prescribe a split.
* In a separate set, predict with the same incoming flux
  and two open outlet levels. Discard the trial and commit
  its mean outflows as two fixed discharges over the step.
  Compare a version that retains each outlet face separately.
  This is a reduction of the network exchange, not the whole
  network. The high-level inlet Newton correction is absent.
* Repeat each predicted-outflow test with 70% of the current
  step and 30% of the previous predicted flow, mimicking
  the host network time weights. Retain total and per-face
  variants. Isolate the earliest transfer that introduces
  a split discrepancy.
* Test both native schemes over the same 960 s with the same
  30 s ramp, pressure levels and 0.1 m cells in the flat full
  rectangle, sudden expansion, A1 and high flat D1. Primary
  network interval is 0.1 s. Also run A1 and expansion at
  0.025 s. Use the same crest-preserving mesh and discharge
  as the earlier test and physical unit system. No shorter
  step is needed here. Optionally repeat flat controls with
  transverse reflection if grouped controls show asymmetry.
  Include still water at the A1 bed.

## Evaluation

Report net inflow and bilateral outlet flows, net side
fraction, head, maximum speed, closure, min depth, substeps,
time oscillation and gross reverse traffic over the last 20 s
at the same five elapsed windows. For a steady numerical control
use the earlier 0.1% discharge, 0.2 point swing, 0.1 mm head
variation, positive net branches and one-part-per-million
volume checks. Require the fixed level controls to agree
under regrouping within 0.05 share point and the rectangle
to give its width share. A key increase exceeds one share
point under otherwise identical settings, or fails steady
controls. If the directly prescribed levels still diverge,
investigate core momentum before ascribing the error to
coupling. If only the exchange differs, investigate time
weighting and partial recycling separately. Report both
components when present. Do not infer the physics of the
real flume or select a fix solely from these controls.
