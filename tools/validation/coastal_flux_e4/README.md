# E4: linear conservative transport from a quadratic streamfunction

This experiment follows the rejected E3 whole-cohort run. It changes the local
transport representation rather than its engineering acceptance thresholds.
E3 triangle1996 has two prescribed join edges, completely fixing its two constant
transport components. The additional velocity gradient there comes predominantly
from dividing that constant transport by sloping depth. Reweighting the same
constant-vector space cannot change those constraints.

E4 uses continuous P2 streamfunctions: three vertex values and three midpoint
values per triangle, with shared edge values. After removing the arbitrary
constant, each triangle has five linear, divergence-free transport degrees of
freedom. Two join edges each impose zeroth and first normal moments, leaving one
local transport degree of freedom. This is a structural opportunity, not a claim
that the resulting gradients or tangent jumps improve.

The midpoint constraint follows directly from the quadratic edge polynomial:
`psi_mid=(psi_a+psi_b)/2 - 3*sign*M1/4`. Here `M1` integrates the outward
transport density against `2s-1`; `s` follows the canonical sorted coast edge.
Both desired moments use two-point Gauss integration, exact for a quadratic
depth-times-velocity trace times this linear test function. The linear result
retains only the first two moments. It does not match the full quadratic trace.

The energy is the fixed spatial integral `|grad psi|²/H_bed(x)`. Its declared
16×16 Duffy-Gauss quadrature is compared with8×8 without selecting a rule from
current or dye outcomes. Instantaneous depths never change the solve operator,
so endpoint and midpoint solutions retain the exact quadratic temporal forcing.
All actual depths must remain finite and at least0.1m.

The direct point carrier is `u_base + curl(psi)/H`, using quadratic Lagrange
gradients and actual barycentric depth. A native implementation must carry both
vertex and edge midpoint coefficients; projecting velocities to original nodes
would invalidate this experiment. Edge ordering is the lexicographically sorted
list of unique undirected vertex-index pairs. Hi/lo F32 splitting applies to
both coefficient types and their temporal bubbles. No native implementation or
production deployment is included in this prototype.

Continuous streamfunction guarantees continuous normal transport, but its normal
derivative—and therefore tangential transport—can jump. The existing tangent
jump gate is retained, along with speed, gradient, every-cell and boundary flux
gates. Zero added divergence preserves, rather than repairs, the baseline's
absolute water budget. Development uses the same16 E3 points; full1345-point
validation remains necessary before any eligibility claim.

Continuous extrema are found by an analytic reduction to edge stationary
polynomials, solved in floating-point arithmetic. They are not certified
interval-arithmetic bounds. Nonfinite coefficients/roots fail; repeated roots,
constant depth and dense independent manufactured comparisons are tested. The
original seven-point speed panel is retained for comparison with E3.

The E4 declaration predates the E3 current diagnostic outcomes received later
on December5. No E4 design or acceptance threshold uses those outcomes.
