# Cubic coastal transport: physical consistency and numerical reliability are separate

This is a research candidate, **not an admitted or deployed replacement**.
The higher-order representation overcomes the earlier P2 construction barrier
at the previously problematic hourly states. The complete construction still
contains unresolved numerical statuses. No candidate radar score, native
particle experiment, dye improvement or forecast gain is claimed.

| Stage | Admissible original energy solution | Solved constrained construction | Rejected AlmostSolved |
|---|---:|---:|---:|
| Original unscaled development endpoints (8 needed) | 2 | 3 | 3 |
| Energy-scaled development endpoints and intervals (12 tasks) | 3 | 9 | 0 |
| Energy-scaled full hourly endpoints | 83 | 254 | 0 |
| Energy-scaled full interval bubbles | 80 | 239 | 17 |
| One tighter linear-refinement retry of all 17 failed intervals | 0 | 4 | 13 |

The scaled development candidate passed the original 16 physical times in both
float64 and decoded high/low representations, with an independent Cartesian
audit. The full construction finished all 337 hourly and 336 interval tasks,
but the 17 unresolved interval statuses stopped admission. The single declared
refinement hypothesis did not resolve every case, so its predeclared stop rule
was applied. There was no solver-setting sweep or acceptance of AlmostSolved.

## Representation and exact scope

The baseline is raw remapped WCOFS; the legacy coastal correction is replaced,
not retained beneath another correction. All caps still reference the same-time
original control. Geometry, source fields, 66 join edges and support remain fixed.

A globally continuous cubic Bernstein streamfunction has 10 local controls:
three vertex values, two controls on each edge, and one cell-interior control.
These are polynomial controls, not values at arbitrary interior sample points.
Its curl `q=(psi_y,-psi_x)` is quadratic transport. Velocity is evaluated as
`u_raw + q/H_actual`; interpolating a nodal approximation of q would change it.

Exact join zeroth and first moments are imposed algebraically. Land-edge
streamfunction traces are constant; shared traces give continuous normal
transport. Curl adds zero divergence. This preserves the raw field's remaining
absolute continuity residual: it does **not** close the full water budget,
reconcile independent level fields, or establish a dynamically coupled solution.

Whole-triangle sufficient bounds use positive rational Bernstein weights. The
velocity numerator `uH+q` and gradient numerator
`grad(u)H² + H grad(q) - q tensor grad(H)` are quadratic. Bounding each numerator
control-vector norm against its positive denominator control coefficient gives
a continuous spatial upper bound. The interior tangent-jump bound is constructed
similarly on every shared edge. These bounds are sufficient, not exact maxima
or necessary feasibility conditions. Failure of a certificate need not mean
the real field exceeds the cap.

Time remains the original **1,345-point screen**, not a continuous-time proof.
Independent endpoint solutions are shared by adjacent intervals; one bubble is
constrained jointly at quarter, half and three-quarter time. Its interpolation
does not claim to be the constrained optimum between solved times. High/low
float32 endpoint and bubble components are decoded separately before interpolation.

## Numerical history, including rejected hypotheses

Three original development endpoint solves returned AlmostSolved. Independent
physical reconstruction found their fields within all unchanged bounds, but
that did not override the Solved-only rule. Their cone matrices, returned arrays,
solver residuals, exact source and logs were retained.

One separately frozen common energy nondimensionalization used `x=s*y` and
divided the quadratic objective by `s²`, with s equal to the square root of the
unconstrained lift energy. The positive energy quadrature subtracts local gauges;
zero energy uses s=1. This leaves the exact feasible set and exact minimizer
unchanged. It changes the units of numerical convergence tests. Identical
numeric absolute or max(1,...)-floored relative gap tolerances are **not**
identical original-energy precision.

For the 493 Solved constrained tasks in the full scaled construction, the
maximum original-unit QP objective gap is 1.29608 and the maximum original-unit
Clarabel relative-gap measure is 0.294858. The largest energy gap relative to
total lift-plus-correction energy is only 1.99148e-9. These statements are
compatible: a small correction's optimum can be comparatively imprecise while
the total energy is dominated by its fixed lift. Do not describe Solved as exact
minimum energy. Complete per-task values and rejected-case gaps are retained.

An exact replay of interval 101 reproduced returned primal and dual arrays bit
for bit. Its residual worsened late in the interior-point iterations: one
iteration narrowly missed the objective-gap tolerance; the next met that gap
but missed primal feasibility. It stopped after 17 of a maximum 200 iterations,
not because the iteration or time budget ran out.

After reviewing the [pinned Clarabel implementation](https://raw.githubusercontent.com/oxfordcontrol/Clarabel.rs/v0.11.1/src/solver/core/kktsolvers/direct/quasidef/directldlkktsolver.rs), one uniform refinement
hypothesis set the linear solver's absolute and relative residual tolerances to
64 times double-precision machine epsilon, allowed 30 corrections, and required
at least 10% improvement to continue. Regularization, outer tolerances, objective
and physical gates were unchanged. The internal refinement trajectory was not
observed, so this was a bounded hypothesis, not proof of the failure mechanism.
Only four of the 17 cases became Solved; 13 remained AlmostSolved. It was stopped.

## Complete non-admitting physical postmortem

The separately frozen postmortem uses the **original scaled full run**, including
all 17 rejected returned bubbles. It does not substitute the refinement retry.
Every one of the 337 endpoints and 336 bubbles is retained. All original 1,345
times and both numeric representations pass the same physical gates in both
producer and independent evaluations. The largest bound disagreement is
2.998e-15. Maximum certified speed and gradient ratios are approximately
1.999998 and maximum tangent-jump ratio is 0.999999113. Join flux and first-moment
residuals are below 4.26e-10 and 2.77e-10 m³/s respectively. The admission status
remains permanently false for this experiment.

Independent checks reconstruct cubic polynomials from ten streamfunction value
evaluations in Cartesian coordinates, then differentiate those polynomials.
They do not import the producer's derivative or optimizer routines. Compact
inputs retain exact source hours and only Bay donor nodes actually used by the
join; no unretained values are fabricated. All 8,454,670 physical field scalars
at the 1,345 times match the original reader exactly.

A separate exact interval-integration certificate checks all 753,648
cell-intervals in both numeric forms. The largest added cell volume is
1.048e-7 m³ per hour, equivalent to at most 2.355e-17 m/s in the cell's
area-normalized continuity residual. Thus the returned cubic increment preserves
the raw residual to roundoff. Replacing the legacy correction restores the
near-join residual RMS from 0.0029344075 to the raw value 0.0003525901 m/s,
an approximately 8.32-fold reduction in that particular inconsistency.
This is a physical accounting improvement of the returned research field;
the nonzero raw residual and raw land-boundary leakage remain unresolved.

| Frozen budget mask | Cells | Existing control residual RMS (m/s) | Raw / returned-cubic residual RMS (m/s) |
|---|---:|---:|---:|
| All coastal cells | 2,243 | 0.00059991698 | 0.00055328809 |
| Near join | 43 | 0.00293440751 | 0.00035259007 |
| Uncapped | 418 | 0.00061378624 | 0.00023743988 |
| Cap-touching | 1,825 | 0.00059708008 | 0.00059708440 |

The 8.32-fold result is specific to the near-join mask. The whole-grid change
is much smaller; the cap-touching mask is effectively unchanged and very
slightly worse. The complete independent reference ledger and every added cell
volume are retained, rather than selecting only the favorable mask.

Even a complete passing physical postmortem cannot establish observational skill,
robust optimizer convergence, native evaluator parity or dye accuracy. Those
admission stages were not run. The exposed November 21–December 5 window is a
retrospective experiment, not an independent as-issued 14-day forecast test.

## Public reproduction

Download `evidence/manifest.json` and every `cubic-evidence-*.tar.gz` archive.
Extract them into one empty directory, place the manifest there, and run:

```sh
python source/reproduce.py .
```

Python, NumPy and SciPy suffice. The program verifies every retained payload and
independently recomputes the complete physical postmortem from all returned
coefficients and compact exact inputs, then repeats the additive interval-budget
certificate against its frozen reference ledger. It never admits the candidate or calls
the optimizer. Each published archive is below 8,000,000 bytes.

The completed offline Windows replay verified all 931 payload hashes and repeated
all 1,345 physical times and 753,648 cell-intervals in both numeric forms. Its
largest added volume was 1.179e-7 m³ and largest added rate 2.522e-17 m/s.
These roundoff values differ slightly from the original compute results above;
the largest per-cell difference between platforms was 1.572e-7 m³. Numerical
replay is therefore not bit-exact, while input payloads remain byte-exact and the
raw/control budget summaries are unchanged. Both original and portable summaries
are retained in `evidence/reproduction.json`; no new numerical acceptance
threshold or solver-status override was introduced.

The package retains original source snapshots, frozen plans, complete solver
status tables, conditioning and refinement history, independent partial and
full audits, original-unit objective precision, logs and launch/resource receipts.
Large conic systems remain on compute with exact hashes and replay instructions;
they are not duplicated in the public download. Re-extracting compact inputs
against the full source archive requires that original archive, whose identity
is recorded explicitly. This distinction is retained in the reproducibility claim.

Compute stayed within four CPU equivalents and 10 GiB for this study; the full
construction used three CPU equivalents and 8 GiB while completed P2 evidence
was packaged separately. Numerical threads were one per worker, swap was zero,
and all jobs used `fdmr-research-hour.slice`. No production optimizer dependency
or production physical field was changed.
