# Fixed diagnostic interpretation

This experiment isolates hydraulics from the separate scalar reconstruction
candidate. Its baseline is commit `48d8caff`. Every geometry and forcing is
synthetic; the fine run supplies a numerical comparison, not observed truth.

For a homogeneous column at rest, with fixed boundary levels, no friction,
and no momentum advection, the existing native pressure update followed by
continuity reduces each spatial gravity mode to a kick followed by a drift:

```
v_new   = v_old - h * omega^2 * eta_old
eta_new = eta_old + h * v_new
S(h)    = [[1 - h^2*omega^2, h], [-h*omega^2, 1]]
```

Each matrix has determinant one. A constant step has unit-magnitude
eigenvalues when `h*omega < 2`. This fact does not give a common conserved
quadratic form for arbitrary sequences of different steps. Products of
individually stable matrices can have an eigenvalue outside the unit circle.
The diagnostic therefore calculates the ordered cycle product from actual
native step durations, retaining every spatial mode.

The pre-replay calculation uses the initial 40 m depth, 125 m cells and the
62.5 m distance to each level port. At Courant 0.7, the clipped 30 s schedule
predicts strongest growth at mode 27 of 32: cycle radius 1.059157668 and growth
rate 0.001915798/s. Equal partition predicts unit radius. The 15 s and
half-Courant30 s controls also predict unit radius; the initial 60 s schedule
predicts weaker growth. These assumptions omit changing depth, friction,
momentum advection and responsive finite-column boundary feedback. Agreement
with a nonlinear trace is evidence about a mechanism, not an unconditional
stability theorem for an altered scheduler.

Observed errors are projected onto all 32 fixed Dirichlet gravity modes over
the exact shared 60 s grid from 0 through 12000 s. All five adjacent windows
`[0,1200]`, `[1200,3600]`, `[3600,6000]`, `[6000,8400]`, `[8400,12000]`
are retained. Mode 27 is highlighted because it was predicted before the new
coupled replay. The 89424 s terminal state and its shortened final interval
are separate diagnostics; they cannot substitute for common support.

The isolated internal-interface control has a different known answer. With
prescribed uniform velocity, the native wet/wet mean face area gives the
centered explicit recurrence `A_i' = A_i - C/2*(A_(i+1)-A_(i-1))`. A Fourier
mode has multiplier `1-i*C*sin(theta)`, while the neutral continuum mode
translates without amplitude growth. The frozen index 8 mode on 32 cells,
`C=0.00192`, and 2000 steps predict only about 0.37% amplitude growth. This
small predetermined effect is retained without retuning and is not presumed
to explain the much larger coupled hydraulic anomaly.
