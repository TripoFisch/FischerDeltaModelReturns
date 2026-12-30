# Width without a vertical jump

The earlier [two-level trial](benches.md) missed two intermediate widths
by over a kilometre. Use the same ten real sections, same three withheld
winters, same input of observed instantaneous flow only, and the same
sensitivity omitting two records with closure error over 2%. No stage
is used. Split by training widths exactly as before.

* Use a continuum of bench heights. The low width is the training median
  below the largest log-width jump, full width the upper median. Start the
  slope at the largest lower area divided by the low width. End when the
  integrated section reaches the smallest upper area. Use the exact integral
  of depth to power 5/3 over bench strips. Fit one geometric-mean conductance
  to all training rows. Also test the upper maximum instead of upper median.
* A distinct alternative sets transition flow at the geometric mean of the
  largest lower flow and smallest upper flow. Fit the conductance from lower
  visits only. Use either a vertical step or the same ramp spread starting
  there. Keep the low branch open once the upper branch wets.
* As a separate control, interpolate log width and log area between
  measured flows and hold endpoint widths constant. Extend area at power
  3/5 outside observed support. Do not assign a discharge to a dry wetland.

Compare all approaches against both rectangles, power fits and the earlier
area-based bench by absolute and log errors in all three quantities. Use
width, area and speed measured at the same section. Check any gains across
each held winter and after the two exclusions. Report extrapolation,
sensitive cases and failures. Require no worse scores across these checks
before considering a transfer. Geometry remains local research.
