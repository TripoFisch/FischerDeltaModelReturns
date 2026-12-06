# Proposed next native hydraulic experiment

Follow-up: this original review is retained as the design record. The
[native integration experiment](../../tools/validation/gate_native_midpoint/README.md)
now implements the bounded one-layer research entrypoint; its complete
numerical/dye verification is ongoing. Production defaults remain unchanged.

Read-only integration review, 6 December 2026. This is a proposal for review,
not a frozen matrix, implemented solver, numerical result or field-skill
claim. No native code, scientific package or production setting changed.

Reviewed native commit: `dc053fe2658049ec5e2a088f21dad03d657542bd`.
This proposed component sits within the broader
[Bay–Gate–coast design](gate-strait-coast.md); it does not implement that
regional replacement.

## Recommended seam

Add a small, feature-gated **fixed-coefficient pressure/continuity trial operator**
in a new `crates/fdmr-math/src/layered/barotropic_midpoint.rs`. Keep it independent
of `Block` mutation, scalar reconstruction and the outer coupler. Its input is
explicit positive storage M, reference face area A, face distance D, oriented
endpoints, starting levels/velocities, interval and prescribed midpoint forcing.
Its output is endpoint state, one signed water amount per face, explicit work,
solve residual and a success/refusal status. First match the frozen Python
`Graph.midpoint` and reference fixtures in Rust. This is a useful native
component without claiming that the nonlinear layered equations are solved.

The horizontal solve couples cell levels across the graph. The existing
per-face tridiagonal solve couples vertical layers and cannot provide this
new pressure/continuity operator by changing its coefficients alone.

The first adapter should be a separate research entry point, leaving
`advance_transport` and its default arithmetic unchanged. Admit only one wet,
homogeneous layer with rectangular fixed-width storage, declared frozen face
areas, zero wind/friction/entrainment/dispersion, and pressure/continuity-only
momentum. Nonlinear momentum advection must be explicitly excluded, not quietly
left in the update. Closed and prescribed-level ports can use the already
derived work contract; initially refuse Flow ports and changes of boundary kind.
Unsupported geometry or physics must return a named refusal before mutation.
Do not advertise this as a general new `Layered` integrator.

Use `M_i = width_i * cell_length_i` and explicit reference A and D only inside
that declared linearization. Recomputing them from each new `Column` changes
the energy metric and invalidates the proof already tested. Variable widths,
moving layers, density pressure and wet/dry transitions need a later derivation.

## Exact current integration points

| File/function | Relevant behavior and candidate requirement |
|---|---|
| `crates/fdmr-math/src/layered.rs:750`, `Block::advance_transport` | Validates inputs, then repeatedly mutates the block. Boundary/wind/tracer interpolation uses the start fraction `t/dt` (around line 809). A midpoint candidate needs both accepted half-step midpoint times in the original outer interval. |
| `layered.rs:830`, `Block::substep` | Builds columns, picks external-wave CFL duration, computes per-face pressure/advection and vertical stress solve, then commits `self.u`. Replace neither just its pressure term nor just its timestep schedule: the new trial must solve pressure and continuity together. |
| `layered.rs:655`, `cell_column`; `:255`, `Column::weight` | The former reconstructs nonlinear levels and mutates `guess`; the latter includes density pressure. Trial rollback must cover hints as well as public arrays. The homogeneous fixed-coefficient operator cannot claim this full pressure law. |
| `layered.rs:1049–1102`, flow construction and call to `transport` | Current flux uses updated velocity with old columns. Midpoint water is `h*A*(u_old+u_new)/2`; recomputing it as `h*A*u_new`, or using a newly changed A, breaks the new identity. |
| `layered.rs:1136`, `Block::transport` | Aggregates outgoing water, may rescale q, then books scalar/port transfers and continuity. Candidate admission must certify that this limiter will be inactive before any commit. |
| `layered.rs:1362–1391`, horizontal commit | Sets last accepted q, updates area and scalar inventories, and floors water at zero. Commit continuity exactly once; do not first assign the trial's new areas and then call this routine. Any material floor activation invalidates candidate admission. |
| `layered.rs:1568`, `between` | Mixed boundary kinds switch at fraction 0.5; this is a discontinuity, not a linearly varying midpoint forcing. Refuse mixed kinds initially. |
| `crates/fdmr-py/src/lib.rs:2190,2240,2245`, `PyLayered::{fork,save,restore}` | Clone state and transport audit; fork intentionally has no saved rollback slot. Any new selector, reference coefficients, controller history and diagnostic audit must have explicit clone/save semantics. |
| `tools/validation/gate_coupling_prototype/coupling.py`, `CoupledColumns.step` | Restores the same starting native state for every endpoint-guess iteration and commits only converged port amounts. Its outer save must never be overwritten by nested adaptive trials. |

The existing `shallow2d.rs:934`, `solve_levels`, offers a related matrix/face
layout, not a drop-in solver contract: it uses a basin-scale absolute tolerance
and returns a vector after iteration exhaustion or nonpositive curvature.
The new SPD component must return explicit convergence/refusal, a measured
backward residual and bounded cost. Avoid coupling this experiment to changes
in the operational shallow-water solver or adding a large general dependency.

## Commit and rollback contract

1. Calculate a full trial and both half trials on private state. Preserve the
   existing block, its hints, report, accepted clock and outer saved checkpoint.
   Only the two accepted half steps may contribute transfers or work. Native
   invalid-input prevalidation is not currently a general transactional advance
   guarantee; the candidate wrapper must supply and test its own transaction.
2. For each accepted half step, check every donor's total outgoing face amounts
   against its starting water, including two-face fan-out. Positive endpoint
   depth alone is insufficient: simultaneous incoming water can hide gross
   over-export. If the donor cap would bind, reject/refine with a bounded rule;
   do not rescale q after the pressure solve and retain the energy claim.
3. Use the same signed face amount for both owners, port ledgers and the scalar
   kernel. If reusing `transport`, let it perform the sole area/scalar commit
   on a private block; verify its accepted amounts and final volume against the
   trial before accepting that block. Start with zero salt/dye, then separately
   admit constant and nonuniform passive scalars with existing donor-cell
   transport. Keep minmod selection out of the initial hydraulic comparison.
4. Preserve gross in/out contributions per accepted half step. Opposite half
   steps must not cancel before port reporting. Last-substep `flows()` must be
   documented as the actual accepted discrete flux rate, distinct from endpoint
   momentum; do not force endpoint `u` to equal mean q/A.
5. Bound trial count, minimum duration, solver work and clock progress. End at
   the exact declared exchange boundary, retaining the last partial interval.
   An exhausted candidate leaves every owner and ledger at its accepted start.
   A private factor cache must be bounded and keyed by geometry identity plus
   duration; mutable `Block.params` must not silently invalidate cached physics.

Energy stability does not ensure positivity or accuracy. Midpoint can produce
negative depth at a large step. Do not clip that result. Preserve the frozen
physical norm and budget rule in any controller port; error references remain
outside the controller. Accuracy tolerances still need independent checks.

## Required tests to declare before execution

- **Default isolation:** the existing 7,795-record donor-cell identity witness
  must remain bitwise identical with the research feature off and compiled on;
  existing scalar, wedge, lake, port and binding tests remain enabled.
- **Native operator parity:** replay the existing fixed-input manufactured
  cases and original timestamps against the independent Python reference,
  including repeated unequal clocks, the shortened final interval, nonuniform
  positive coefficients, reversed edge orientations, the null mode and
  prescribed boundary work. Retain every component error and all failures.
- **Independent arithmetic:** reconstruct cell water from face incidence,
  momentum from endpoint levels, external water and work from accepted amounts;
  check backward residual, finite states and the same fixed energy metric.
  Include the h*omega sequence 1/1.9 counterexample without tuning it away.
- **Positivity/refusal:** near-dry positive starts, negative trial endpoints,
  two outward faces, incoming/outgoing cancellation, invalid geometry, unsupported
  multilayer/closure/Flow/type-switch cases, solver exhaustion and trial-cap
  refusal. Check unchanged full state, report and saved outer checkpoint.
- **Clock semantics:** a linearly varying head whose integral is known, forward
  and reversing port orientation, half-step forcing times and exact terminal
  support. Verify that rejected trials do not consume forcing or book work.
- **Scalar bridge, separately admitted:** constant concentration under divergent
  water, unequal volumes, reversal and fan-out; nonuniform passive dye cannot
  change hydraulics. Salt/dye inventories and gross port loads must close using
  the identical accepted amounts. No post-acceptance clipping or density claim.
- **Restart/coupling:** clone and save/restore during motion and reversal, after
  a rejected trial, and across an outer Picard retry; continuous/resumed states
  and ledgers must match. Then test the finite storage doubles with exact opposite
  accepted amounts, failed convergence rollback and fixed external increments.
  A monolithic fixed graph's energy proof does not automatically apply to those
  independently iterated endpoint boundaries.

Use the existing frozen water/momentum/work/solve tolerances and common-time
accuracy target for exact parity fixtures; declare any necessary native
roundoff allowance before values. Record accepted/rejected work, memory and
runtime. The next decision is whether a bounded native trial and transaction
are correct and maintainable, not whether the real Gate is more accurate.

