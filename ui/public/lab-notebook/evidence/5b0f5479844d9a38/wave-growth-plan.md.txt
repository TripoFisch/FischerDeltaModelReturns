# Does the predicted unstable wave grow in a closed basin?

Registered 29 December 2026 UTC after the [linear stability calculation](sill-acoustic-plan.md).
That calculation found narrow instability bands when the solver
takes one short final substep followed by a full step in the next
cycle. Unequal-step growth could be an artifact of the analytical
reduction. Remove every gate, open boundary and topographic cause,
then test the actual grid. No field outcomes or protected dates.

## Controlled experiment

Use the unmodified grid module, the equal-remaining-step candidate,
the half-Courant control and both changes together in a separate
scratch harness. Run a 24 by 24 closed flat basin at the Dutch
0.0968 m water depth, 0.1 m cell size and zero roughness with
no wind or imposed flux. Initialize at rest with a single
cosine-cosine water-level mode of amplitude 1e−8 m. Use (23,23),
(23,0), (1,0), (12,12) and (3,2), ordered in the two coordinate
directions with wavenumber index times pi over the basin length.
Use both 0.10 s and every 0.005 s interval from 0.05 to 0.20 s
inclusive. Use the modes as specified, including the longest
waves and all intervals where the current scheme should be stable.
Test 60 host cycles, and check the predicted growth independently
from the actual observed amplitude.

Track signed projection onto the original mode, total quadratic
linear wave energy, net volume, minimum depth and substeps in
each case. Predict amplification using only the linear equations,
depth, zero background velocity, and the declared interval. Do
not substitute measured peak speeds in that prediction. Compare
the first 20 cycles separately from later times when the water
may move enough to change the active Courant bound. Report the
largest energy gain across the entire time series. Use three
amplitudes (1e−9, 1e−8 and 1e−6 m) at any primary interval with
substantial growth and its nearest stable intervals to distinguish
a numerical wave from an amplitude-specific artifact.

## Conditions for a numerical finding

A gain above 100 times initial energy is a failure in the closed
basin. Use the same limit on the linear trace to define predicted
strong growth. Compare predicted and observed onset, disagreements
and the stable intervals. Require relative volume error under
1e−10, finite states, nonnegative depth and no amplification above
a factor of five in any equal-step run. Report the longest-wave
angle or period errors, where resolvable, separately. In at least
one excited case require the same failure direction under both
amplitude variations before proposing a regression test.

Retain a small reproducing check if the mechanism survives.
Run the module's original tests against both the original and
equal-step harnesses, and inspect the numerical regression
separately. A validated numerical failure supports a solver-level
proposal. It cannot justify a specific intervention for the
Dutch physical channel or for the Bay. Do not touch shared code
or builds. This is independent of forecast scoring.
