# Fixed-coefficient barotropic midpoint: stage 1

This separate manufactured prototype tests a common energy property. It does
not alter the native layered solver, use observed Gate currents, fit parameters,
or add passive transport. Fixed positive cell storage M, face area A and face
distance D are assumptions, not dynamically updated geometry.

Incidence B is face by node, with -1 at source and +1 at destination. Partition
internal and prescribed nodes as B_I and B_E. The equations are

```
M eta_dot = B_I.T A u + s
u_dot = -g D^-1 (B_I eta + B_E eta_external)
E = (g eta.T M eta + u.T A D u)/2
```

The midpoint solve is SPD for positive coefficients:

```
K = M + h*h*g/4 B_I.T A D^-1 B_I
K eta_mid = M eta_old + h/2 B_I.T A u_old
            - h*h*g/4 B_I.T A D^-1 B_E eta_external_mid + h/2 s_mid
u_new = u_old - h*g D^-1 (B_I eta_mid + B_E eta_external_mid)
eta_new = 2 eta_mid - eta_old
```

Every face has one signed integrated water amount h*A*u_mid. Its incidence
updates both owners. Prescribed nodes instead receive an explicit external
ledger. The discrete energy increment must equal
`-h*g*u_mid.T*A*B_E*eta_external_mid + h*g*eta_mid.T*s_mid`.
E is physical energy divided by constant density, with units m^5/s^2; only
rho*E is measured in joules. The prescribed-work identity uses discrete
midpoint quadrature and does not assert exact continuous forcing response.
The external-owner water ledger is B_E.T*(h*A*u_mid); supply to the internal
domain has the opposite sign.
The same quadratic metric is preserved at any sequence of positive timesteps
when prescribed heads and sources vanish. Large timesteps still cause phase
error. Fixed-boundary energy may be conserved while water crosses the boundary.

## Frozen matrix

1. Eight clock controls: all seven retained native early 0–12000 s step
   sequences, plus the coupled30 terminal 89100–89424 s segment as a separate
   initial-value problem. Do not bridge the missing time window. These clocks
   drive a fresh homogeneous 32-cell, dx125 m, width500 m, depth40 m channel
   between zero-head endpoints. The initial surface is Dirichlet mode27,
   amplitude 0.0001 m, and velocity is zero. Compare midpoint with mathematical
   linear kick/drift on exactly the same steps. Retain the first nonwet
   baseline state and its subsequent mathematical trajectory, explicitly
   invalid as a physical water state; midpoint refuses such a state.
2. Periodic phase controls: 32 cells with the same geometry, unique modes
   3/11/15, amplitude0.0001 m, traveling-wave initialization using the staggered
   face coordinate. Run h0.5/0.25/0.125 s to exactly600 s. Compare with the exact
   semidiscrete oscillator; separately report continuum phase mismatch.
3. Positive nonuniform closed geometry: 12 cells, M_i=50000*(1+.2*cos(i)),
   11 faces, A_f=18000*(1+.15*sin(f)), D_f=100*(1+.2*cos(f)); depth40 m;
   eta_i=0.0001*cos(2*pi*(i+.5)/12), u=0. Repeated steps[1,1.9,3.1,.7]
   end exactly at1200 s. Repeat with every edge orientation and initial
   velocity reversed; compare eta and orientation-adjusted u exactly within
   floating-point tolerance, not by an inferred graph coordinate.
4. Finite storage columns: 32 channel cells as above plus two internal nodes
   M=[20e6,80e6] m2, depth40 m, joined at half-cell distance62.5 m. Initial
   column levels[0.0001,0], all channel levels/velocities zero. Repeated
   steps[17,37,53,11] end at12000 s. This is one graph, no Picard iteration or
   claim that a real Bay/coast basin has been represented.
5. Constant-level/null-mode: periodic32 with eta0.0001 m and u0.00001 m/s,
   steps[17,37,53,11] to1200 s. Test unchanged surface and velocity.
6. Prescribed-work control: uniform16 cells, dx125 m, width500 m, depth40 m;
   left prescribed head0.0001*sin(2*pi*t/300), right0; cell7 source
   0.01*cos(2*pi*t/200) m3/s. Evaluate both at each step midpoint. Repeated
   steps[1,1.9,3.1,.7] to1200 s. Audit external water and energy-work ledgers;
   do not apply a closed-energy test.
7. Dimensionless oscillator: omega1, repeated h[1,1.9] for100 cycles,
   initial(eta,v)=(1,0). Independently calculate both cycle products;
   kick/drift radius2.379795897 is the pre-existing counterexample. Midpoint
   must preserve eta^2+v^2 although its phase is inaccurate.

## Fixed acceptance and reporting

Freeze all source, scorer and clock hashes before execution. No case selection
or clock tuning after outcomes. Save every timestep, input geometry, integrated
face amount and explicit work/source inputs. The independent auditor rebuilds
incidence from edge endpoints and does not import the solver's matrices.

* Geometry, clocks and states must be finite. Geometry/steps must be strictly
  positive. Invalid incidence/shapes/nonfinite inputs and candidate water
  depth<=0 must raise without mutating input state.
* Report maximum local water residual (m3), momentum residual (m/s), SPD solve
  backward error, per-step work residual, cumulative energy/work error and
  global external-water residual. Water tolerance is1e-7 m3 +1e-12 times the
  maximum of relevant inventory/throughput. Momentum tolerance is1e-12 m/s
  +1e-10 times the compared term scale. Backward solve error<=1e-12.
* Energy tolerance is1e-12 +5e-10 times the maximum of initial energy, maximum
  energy and cumulative absolute work. The weighted skew-adjoint and Cayley
  identities have relative Frobenius tolerance1e-12. All tolerances are frozen
  before new outcomes; no fitted damping or mixing.
* At600 s the semidiscrete weighted-state error must shrink with each phase
  refinement; expected error ratios are3.5–4.5. Report every ratio and phase
  mismatch even on failure. Continuum spatial dispersion is a distinct error.
* A receipt pass is not a field-skill or nonlinear-stability claim. No tracer
  stage is admitted until these outcomes are reviewed and separately frozen.

Runs use at most2CPU/6GiB/0swap, one numerical thread, the research systemd
slice and a finite wall limit<=1800 s. No production install or deployment.
