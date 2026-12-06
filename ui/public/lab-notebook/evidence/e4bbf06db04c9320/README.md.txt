# Numerical construction of the same cubic coastal transport field

This study changes the numerical representation of the constrained optimization
problem. It retains the source fields, geometry, actual depths, cubic
streamfunction, quadratic transport, objective, time support, engineering caps,
inward guard and solver tolerances. It does not fit radar or dye outcomes.

The original scaled construction had 17 unresolved interval statuses. The
previous tighter-refinement test left 13 unresolved. Both histories remain
immutable in the parent study's evidence.

## First hypothesis: monotone constraint generation

`plan.json` freezes the first new hypothesis. A full interval contains 110,178
cones and 381,852 rows for 10,158 unknowns. The retained failures concentrate
slack-equation error in nearly active tangent or gradient cones while most
constraints have large slack and tiny dual values. The diagnosis does not prove
that every failure has the same cause.

Starting from the unconstrained quadratic minimum, the algorithm includes all
violated cones, solves that working set, and checks every original cone. It
adds every omitted violation without removing any previously selected cone.
Any unresolved solver status or the 32-round limit rejects the construction.

A reduced optimum that satisfies every original constraint is also a full
optimum in exact arithmetic. For numerical admission, the implementation
reconstructs the full slack and zero-padded dual and checks full-system
stationarity, equation residuals, objective gap, complementarity and cone
inclusions. Reduced solver status alone is insufficient.

The first frozen test resolves 13 of the 17 original failures. Intervals 130,
140, 207 and 330 remain AlmostSolved, so this hypothesis is rejected under its
stop rule. The complete attempt is retained; it is not relabeled as successful.

## Second hypothesis: exact tangent-slab intersection

`canonical-plan.json` freezes an algebraic reduction of the same constraints.
For each edge Bernstein coefficient, the tangent numerator is a geometry-only
linear functional. Let `B` denote that functional in scaled free coordinates.
At time fraction j, its original cone slack is

```
(g, v_j),       v_j = (B x + d_j) / w_j,       w_j > 0.
```

The SOC2 condition is exactly the pair

```
B x <= w_j (g - v_j(0))
-B x <= w_j (g + v_j(0)).
```

The intersection across times is therefore the smallest upper bound and the
smallest negative-lower bound, separately. Exact ties choose the first time.
No approximate duplicate search, threshold-selected row removal or physical
mask selection is used. The common numerator is assembled from geometry; every
original scaled row is checked against that identity to a declared roundoff
bound. All speed and gradient cones are retained unchanged.

The two resulting scalar halfspaces use nonnegative cones. An upper multiplier
mu maps to the selected original SOC dual `(w mu, -w mu)`, and a lower multiplier
maps to `(w mu, w mu)`. Contributions add when both select the same time. This
preserves the dual contribution to stationarity and objective. The selected
solver half-slacks are also mapped back, retaining equation error rather than
replacing all slack by `b-Ax`.

The original full SOC system remains authoritative. Both the canonical and
original certificates must pass, as must every unchanged physical gate.
Independent review added an explicit normalized solver-slack cone-inclusion
check; this strengthens the certificate and does not relax any original gate.

Nineteen manufactured tests pass, including omitted-constraint discovery,
rejection at the separation limit, infeasibility, different upper/lower times,
ties, both dual multipliers on one SOC, and exact mapped stationarity and
objective identities. The separately frozen 17-case test then resolves all 17
original failures, with full original-system certificates and all 51 fractional
physical times passing in both numeric forms. Independent verification also
binds the optimized coordinates through the exact free map to the checked
physical coefficients.

A fresh uniform development cohort then passes all 16 times and independent
verification. The complete fresh construction resolves all 337 endpoints and
336 intervals: 509 constrained Solved tasks and 164 already-admissible energy
solutions, with no unresolved statuses. All 1,345 physical times in float64 and
decoded high/low form pass both producer and independent checks, including the
packed-coefficient to original-task identity checks.

Of the 509 constrained tasks, 401 need one working-set round, 107 need two and
one needs three; the frozen limit is 32. Final working sets range from 1 to 264
constraints, with a median of 11. Every original constraint is still evaluated.
Maximum full original-system primal and dual residuals are 1.036e-11 and
4.487e-11, and the largest dimensionless objective gap is 9.971e-10. No returned
field has a positive guarded-cone violation.

Comparable construction-task CPU decreases from 1,821.61 seconds for the
original 673 systems (17 failures) to 608.53 seconds for the fresh 673 systems
(no failures), about a 2.99-fold reduction. This comparison excludes
initialization and the separate physical audit. The complete fresh producer
including the physical audit takes 541.21 seconds elapsed and 1,020.71 CPU
seconds, with peak memory 1,971,617,792 bytes under the 10 GiB cap.

These are numerical construction improvements. The subsequent independently
frozen matched-radar comparison fails its late aggregate requirements: restored
2 m vector RMSE is 0.248028 m/s for the candidate, 0.246783 for the existing
control and 0.247620 for raw currents. Late blocks B4 and B5 regress by 0.370252%
and 0.119055% against the control. No candidate dye or production promotion is
admitted. See the separate `coastal-candidate-current-contest-20261206` notebook
record for that comparison; no numerical or physical tuning follows its scores.

## Residuals, precision and provenance

Full Euclidean residual denominators follow the pinned
[Clarabel 0.11.1 implementation](https://raw.githubusercontent.com/oxfordcontrol/Clarabel.rs/v0.11.1/src/solver/implementations/default/info.rs):
`max(1, ||b|| + ||x|| + ||s||)` for the primal equation and
`max(1, ||q|| + ||x|| + ||z||)` for stationarity. The original full arrays are
used, not the smaller working-set dimensions. Explicit per-cone tests also
prevent a large residual denominator from concealing a bad cone block.

The earlier energy-scaling precision caveat remains: the same dimensionless
objective tolerance is not the same original-energy absolute precision.
Finite residuals and gaps are recorded; a Solved status is not an exact minimum.
For the final 509 constrained tasks, the original-energy absolute gap reaches
1.04197 and the max-one-floored relative measure reaches 0.606531, while the
maximum energy gap relative to total lift-plus-correction energy is
1.99381e-9. The study does not claim uniformly better original-energy
optimality precision.

`metadata-amendment.json` records a serialization-only change before the fresh
uniform cohort: repeated argmin lists become hashes of their exact little-endian
int64 bytes plus counts. The arrays used by the optimizer and dual map are
unchanged, and the first 17-case source retains the complete lists.

All compute work uses `fdmr-research-hour.slice`, at most four CPU equivalents
and 10 GiB, zero swap, with one numerical thread per process. No production
solver dependency or live physical field is changed by this research code.

## Public reproduction and maintained source

Download `evidence/manifest.json` and all 22 `cubic-numerics-*.tar.gz` archives,
extract them into an empty directory, then run `python source/reproduce.py .`
with Python, NumPy and SciPy. This verifies 958 payload hashes, restores two
fragmented files exactly, recomputes all 1,345 physical times in both numeric
forms and repeats all 753,648 cell-interval budget checks per form. It does not
rerun the optimizer or independently repeat input extraction from the original
large source archive. The initial independent audit binds packed coefficients
to all 673 task solutions; those exact packed bytes are checked publicly.

The local offline replay passes. Floating derived diagnostics are not bit-exact
across platforms: original compute maximum added volume is 1.048e-7 m³, while
the portable decoded replay reaches 1.310e-7 m³; maximum rates are 2.383e-17 and
2.492e-17 m/s respectively. Both summaries and every per-cell comparison are
retained in `evidence/reproduction.json`. These tiny signed roundoff terms do
not change the raw/control budget comparison or establish exact zero in
floating arithmetic. No physical threshold was widened for the replay.

After science and evidence were frozen, the current numerical-repair helpers
were formatted and checked for readability. All 11 Python helper ASTs are
unchanged by formatting; `evidence/current-helper-format-audit.json` records
before/after hashes and AST parity. Current maintained helpers therefore have
different formatting from their exact executed counterparts. Archived run
source and the public reproduction bundle retain the original executed bytes.
