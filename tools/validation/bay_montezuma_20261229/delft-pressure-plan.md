# Can the channel feel a turn ahead?

29 December 2026 UTC. Earlier observations identify a persistent
outward rise in the Delft experiment, nearly halving around the
endpoints and disappearing downstream. The endpoint behavior is
known before this mechanism test. No observations set a loss
coefficient, phase, lag, strength or onset distance. Evaluate
all available pressure differences, including uncertain ones.
This is a physical reconstruction from a published flume, not a
forecast test. There are no withheld stations or protected periods.

## Forcing and measured response

Use the published horizontal bed, width W = 1.7 m and center
radius R = 4.25 m. Surface gradients are driven by the reported
Q = 0.189 m³/s and independently imposed downstream depth h =
0.18 m, taking U = Q / (h W). A secondary case uses R = 5.10 m
to represent the conflicting label for the inside radius. Keep
endpoints defined by the published angular rather than projected
distances. Do not infer velocity from the plotted water levels.
Repeat at 5 and 10% greater working depth in the reach and
5% smaller depth to expose reliance on a constant value.
Also test the discharge rounded to 0.19 m³/s solely to the
extent supported by the secondary publication.

Evaluate outer minus inner elevation across the two marked positions,
with separate center-to-bank differences. Include entrance, exit
and stations after the bend. Carry over the graphical uncertainty,
and compare the sign of the center relative to the average bank
level. A discrepancy in the absolute datum alone cannot decide
a transverse pressure test.

## Predictions

1. The laterally averaged model has no pressure distinction
   between the two banks. The local curved approximation instead
   predicts an outward gradient U² / (g R) through the full turn
   and zero outside. Compare sampling either endpoint from
   the open curve, closed curve or the arithmetic mean of the
   two one-sided limits. Also test exact integration with radius
   U² / (g r), and the potential vortex u = c / r, where the
   flux through the cross-section fixes c. There is no fitted
   adjustment using the observed levels.
2. The moonshot propagates pressure both upstream and downstream.
   In linear, steady, subcritical shallow water with a small
   constant-width bend, use local streamwise s, outward y,
   surface elevation e relative to the centerline and Fr² =
   U² / (g h). Along-axis momentum gives U u_s = -g e_s.
   Crosswise momentum gives U v_s = -g e_y + U² k(s).
   Continuity gives U e_s + h (u_s + v_y) = 0. Eliminating
   velocity perturbations yields (1 - Fr²) e_ss + e_yy = 0
   and e_y = U² k(s) / g at both banks. Here k(s) is 1/R
   in the turn and zero otherwise. Use an infinite straight
   continuation at each end. Report residual pressure at the
   real endpoints of the 6 m legs as a truncation check.
   Expand the source into odd lateral sine modes with wave
   number b = (2n+1) π / W. Each mode smooths curvature with
   exp(-|s|/l) / (2 l) for l = sqrt(1 - Fr²) / b,
   and contributes 4 (-1)^n U² sin(b y) / (g W b²) times
   that filtered curvature. Check uniform forcing, zero flow,
   long straight tails, reversed flow, mirrored coordinates,
   curvature sign, pressure scaling and mode convergence.
   Reject transcritical or supercritical use.
3. A causal alternative carries acceleration downstream only.
   Test exponential adjustment along the direction of flow
   over distance |U| W / sqrt(g h), one gravity-wave crossing.
   Replace the two-sided kernel by this causal average.
   Keep the same unadjusted local gradients elsewhere.

## Tests and limits

Report mean absolute and root-mean-square transverse errors in
millimetres, greatest discrepancy, worst downstream bias, fraction
within the estimated reading intervals and half-channel errors
separately. Repeat endpoint and interior comparisons with any
axis-overlap measurement excluded. Do not count replicas in the
second paper as independent observations. For a field sensitivity,
a candidate needs better nominal inner-to-outer RMSE than
no lateral distinction and the directly sampled full local
gradient, correct direction through the bend, each endpoint
magnitude 25–75% of the interior mean, interior mean within
25% of the observations, outer-minus-inner error below 2 mm
on both downstream straights and absolute interior error
below 3 mm on every section. Test the same numerical tolerances
in the forcing and radius brackets. Require agreement below
0.01 mm under doubled spectral resolution, zero-flow and
reflection errors below 1e-8 m, and negligible straight-end
rise below 0.01 mm. Show where simple half-pressure averaging
already attains the same error. A pass restricted to nominal
conditions permits a bounded exploratory field sensitivity
only. Independent evidence and a separate experiment would
be required before any use in Sturgeon.
