# Accuracy control without changing the common energy metric

This stage uses the exact fixed-coefficient midpoint implementation from the
previous package. Its source hash is retained. No native Layered Gate,
transport, bathymetry or coefficient update is introduced.

For the homogeneous autonomous graph, let the state be all internal levels
and face velocities, and let W have diagonal blocks gM and AD. The linear
generator L satisfies `L.T W + W L = 0`. Each midpoint Cayley step therefore
preserves `x.T W x`, up to solve/roundoff error. Two half steps preserve that
same metric. Applying Richardson extrapolation to their state would not have
the same guarantee, so this experiment accepts the two actual half steps.

For a second-order method, the one-full-step and two-half-step difference
estimates three times the fine pair's leading local error. The controller
uses `||x_two_half - x_full||W / 3`. Its allowance is a fixed total norm budget
times `h / duration`. Thus the sum of accepted **estimates** cannot exceed
that declared budget. This is not a proof that every true local error is below
its estimate. The experiment independently checks the actual trajectory on
every original output timestamp against an exact semidiscrete reference.

The norm has physical weighting but is a whole-system measure. A 2.5% bound
in that norm is not a 2.5% pointwise velocity or surface bound. Signed surface
and velocity errors, their maxima, and mode amplitude/phase diagnostics remain
separate in the evidence.

The autonomous reference diagonalizes the independently reconstructed
weighted symmetric surface operator. Numerical null eigenvalues within
1e-12 of the declared scale are treated as zero. For prescribed sinusoidal
head and source terms, an independent augmented linear system carries the
sine/cosine phases and is evaluated by a matrix exponential. This reference
has continuous forcing within the fixed linear equations. The accepted
midpoint work ledger still uses its own discrete quadrature; equality of
energy change and booked work does not make that quadrature exact in time.

Rejected full/half trials are temporary calculations. They do not change the
state, accepted clock, face water amounts, volume sources or work ledger.
Accepted adaptive trials book only their two half-step contributions. The
intentional two-trial cap test verifies a zero-commit refusal. Trial summaries
of local residuals are labeled as producer summaries; independent audits use
the retained original-output states and cumulative owner ledgers. Full fields
at every fine substep are not claimed to have been independently retained.

Only the sufficiently resolved periodic phase-control clocks are unwrapped.
Other clock families report wrapped phase and signed state/amplitude error.
The unchanged continuum spatial dispersion is distinct from time error.
None of these checks establishes nonlinear, stratified, wet/dry or observed
Gate skill.
