# Proposed next step: a common-energy barotropic prototype

This is a proposal, not implemented or validated code. The equal-partition
diagnostic is not a general repair: the held-out changing-clock case has a
predicted and observed growing mode. Merely lowering a single-step CFL or
retiming the same kick/drift map does not establish variable-step stability.

## Exact first scope

Start with a separate manufactured, homogeneous, fully wet barotropic channel
operator on the existing cell/face graph. Freeze positive cell storage areas,
positive face cross sections and face distances. Include closed/periodic paths
first, then two explicit finite-storage endpoint columns and prescribed
boundary work. No nonlinear momentum advection, density gradients, layer
entrainment, vertical exchange, wind or wet/dry fronts enter this first proof.
No production default or complete layered solver is replaced.

Let B be oriented incidence (−1 at the face's source cell, +1 at its receiving
cell), M the diagonal cell storage areas, A the diagonal face cross sections,
and D the diagonal face distances. The linear water/momentum pair is

```
M eta_dot = Bᵀ A u
u_dot     = −g D⁻¹ B eta
E         = 1/2 g etaᵀ M eta + 1/2 uᵀ A D u
```

The operator is skew-adjoint in this energy inner product. Implicit midpoint
is its Cayley transform. With fixed M/A/D, it preserves the same quadratic
energy for every positive timestep, so a composition of different timesteps
also preserves it. This is stronger than each step separately having
unit-magnitude eigenvalues. Midpoint still has phase error and needs accuracy
refinement.

The midpoint surface solve is symmetric positive definite:

```
[M + (h² g/4) Bᵀ A D⁻¹ B] eta_mid = M eta_old + (h/2) Bᵀ A u_old
u_new   = u_old − h g D⁻¹ B eta_mid
eta_new = 2 eta_mid − eta_old
```

Every owner's water update must use the same integrated face amount
`h A (u_old + u_new)/2`, with opposite signs across a shared face. Finite test
columns can join the same storage graph. Prescribed boundaries or external
volume additions require an explicit discrete energy-work term; they cannot
be counted as closed-system energy conservation.

## Frozen checks before any implementation claim

1. Derive the weighted skew-adjoint identity and the Cayley energy identity
   independently of the implementation. Check the assembled positive matrices,
   orientation reversal, constant-level null mode, and solve residual.
2. Repeat the existing fixed-boundary mode 27 and periodic modes 3/11/15 on
   the unchanged geometry, including all actual retained native clocks. Also
   retain a fixed variable sequence such as hω = 1/1.9, whose kick/drift product
   is already known to amplify. Test long-run energy and phase separately.
3. Use a predeclared nonuniform positive storage/face geometry and changing
   timestep sequence. Report the maximum weighted-energy drift and exact
   water-budget residual, not just a stability flag.
4. Verify still water and reciprocal endpoint transfers with closed storage
   and with explicit boundary work. Compare analytic/semi-discrete amplitude
   and phase under timestep refinement; retain all harms.
5. Admit passive transport only when those shared midpoint transfers leave
   every donor wet and nonnegative. Check constant concentration, salt/dye
   independence, multi-face donor budgets, and exact rollback on refusal.

An initial tolerance should be tied to floating-point matrix/solve residuals
and declared inventory/energy scales, then frozen before outcomes. It must not
be chosen from the observed error. No fitted damping or added mixing is a
substitute for these checks.

## Boundaries of the proof

The common-energy proof above assumes fixed coefficients. Recomputing face
areas as depth changes changes the energy metric; it needs an additional
nonlinear discrete-work analysis. Stratified pressure couples free surfaces,
moving interfaces and density potential energy. Wind, friction and exchange
have explicit work/dissipation terms. Positivity limiting changes accepted
water transfers and can invalidate the midpoint momentum identity. None of
these extensions inherits the simple homogeneous proof automatically.

Therefore the first prototype should refuse unsupported dry/overdrawn states
without mutation. It should not silently clip an accepted transfer, continue
with mismatched momentum, or advertise support for arbitrary layered physics.
A later general-layered design requires a separate reviewed protocol and
conservation/stability argument.
