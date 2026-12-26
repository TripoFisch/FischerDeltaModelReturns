# Stage 2: phase accuracy with an unchanged energy-preserving step

Approved before implementation or outcomes. This protocol leaves the completed stage-1
package immutable and changes no native solver, geometry, transport or forcing.

## Cohort and common support

Retain all 30 stage-1 graph declarations and initial states. Eight kick/drift
rows have identical physical inputs and clocks to their midpoint partner:
execute each distinct input tuple once per new method, and attach the
same immutable result to both original IDs only after exact hashes prove
identity of geometry, forcing, initial arrays and original output clocks.
Thus no original case disappears and duplicate controls are not counted as
independent evidence. Keep the separate dimensionless oscillator as well.

The exact mapping is frozen in inputs/mapping.json before execution. The two
equal-clock source families may also deduplicate; count actual distinct full
inputs, not the initially estimated 22. Preserve all 30 source IDs.

Every original timestamp is a mandatory endpoint. All metrics compare on that
entire original support; no interpolation, selected end phase, or time-mask
trimming. The terminal 324-second segment stays an independent initial-value
problem. Store signed state differences and all declared failures.

Run three methods on each unique input tuple:

1. Fixed midpoint subdivisions with maximum step 0.125 s.
2. Fixed midpoint subdivisions with maximum step 0.0625 s.
3. Adaptive midpoint step doubling with the frozen rule below.

Each fixed method divides every original interval into ceil(interval/hmax)
equal positive substeps. These are manufactured accuracy controls, not a new
native CFL or production scheduler. Preserve stage-1 unrefined results as the
exposed reference, including its failures and large trajectory errors.

## Adaptive rule, fixed before outcomes

State x consists of all internal levels and face velocities. Use the physical
energy norm ||x||W=sqrt(g*sum(M*eta²)+sum(A*D*u²)). For unforced cases the
fixed scale is ||x_initial||W. For the zero-initial-state prescribed-work case,
use sqrt(g*sum(M))*0.0001 m, a declared forcing-scale surface perturbation.
Never normalize by a fitted or observed outcome.

The total estimated-error budget is 0.02 times that fixed scale, with absolute
floor 1e-12 in norm units. A proposed full step h is compared with two h/2
midpoint steps. Estimate the accepted fine-pair local error as
||x_two_half-x_full||W/3. Accept the two half steps only when this estimate is
at most (0.02*scale+1e-12)*h/duration. Require both accepted half states to
remain finite and positive-depth. No Richardson extrapolation is applied:
the accepted state is exactly the composition of two energy-preserving steps.

Initialize proposed h=min(0.5 s, remaining original interval). After each trial,
set next h to h*clip(0.9*sqrt(allowance/error),0.2,2), using factor 2 when the
estimated error is exactly zero. Carry the suggestion across original interval
boundaries, clipping only the actual trial to the next required endpoint.
The exponent 1/2 follows from allocating a second-order method's local h³
error over an allowance proportional to h. It is not tuned from outcomes.

Rejected trials do not advance time or book any face transfer, source amount,
external-owner ledger or boundary work. The pure graph state is unchanged.
Maximum 1,000,000 trials per unique case, minimum trial step 1e-10 s and finite
numerical-state requirements are hard refusal caps, never hidden retries.
Record failure and the exact accepted prefix if any cap is reached.

Add one intentional cap-refusal control using the mode15/h0.5 declaration,
relative budget 1e-14 and maximum 2 trials. It must fail with zero committed
steps, bitwise unchanged initial state and zero water/work ledgers. This is a
declared refusal test, not an excluded accuracy failure.

## References and frozen acceptance

For homogeneous autonomous cases, independently reconstruct the exact
semidiscrete solution from the weighted symmetric normal modes at every
original timestamp. Report continuum phase separately; spatial dispersion is
unchanged. For the prescribed-work case, independently augment the fixed
linear generator with sine/cosine oscillators at the two declared forcing
frequencies and evaluate its matrix exponential. This supplies a continuous
forcing reference within the same linear semidiscrete model, not physical
truth for a real Gate. The accepted-step work audit remains the exact discrete
midpoint quadrature identity and is reported separately.

Acceptance targets are frozen, not adjusted if cases fail:

* Retain stage-1 finite/positivity, weighted-skew, solve, water, momentum and
  energy/work tolerances unchanged. Report maxima and tolerance ratios.
* Adaptive maximum weighted state error on all original timestamps must be
  <=0.025 times the fixed scale. This is a declared 2.5% manufactured accuracy
  target, not an assumed guarantee from the step-doubling estimator.
* Record estimated error budget spent, actual maximum/final errors, signed
  component errors, mode phase lag and amplitude error, all rejected trials,
  minimum/maximum accepted step, solve count, CPU time, memory and failures.
  Unwrapped phase is admitted only on the resolved periodic phase-control
  output clocks. Other clocks retain signed state/amplitude differences and
  wrapped phase; sparse output must not invent an unwrapped high-frequency phase.
* Fixed 0.0625 s controls must improve maximum/final error over fixed 0.125 s
  where the error is above 1e-10*scale. Report every ratio and any non-monotone
  result; do not demand a near-four ratio where accumulated phase wraps.
* Each accepted fine pair books only its two actual half-step amounts and
  work contributions. A rejection ledger witness and exact state rollback
  test are required independently of favorable accuracy scores.

## Evidence and bounded execution

Freeze producer, scorer, input hashes and exact reference construction before
execution. Save every original-output state, the accepted cumulative per-face
water/source/work ledgers, and a compact record of every trial (time, h,
error/allowance, accept/reject, accepted-step energy/work residuals). Preserve
all exact starting inputs and decisions for deterministic full-step replay;
do not claim that an unretained full substep field was independently audited.
The offline auditor checks raw original-interval owner reciprocity and work
plus the complete trial clock/decision/effort history. Analytic references are
never consulted by the controller.

Use three sequential fixed batches (retained clocks, periodic phase, other
controls). The whole stream, never each concurrently, is capped at 2 CPU/6 GiB/
0 swap and one numerical thread in the research slice, wall limit<=1800 s per
batch. Stop all experiment work at 11:00UTC on 2026-12-06, retaining timeout and
not-executed cases. Bound total raw output at 2 GB uncompressed numerical array
bytes; stop with an explicit retained output-cap failure before exceeding it.
A process-wall or per-case cap is a retained failure,
not permission to broaden or relax the matrix. No new long jobs after 11:45UTC.
No native/default promotion and no passive tracer extension are in scope.
