# Coastal join: local room to improve, global candidate rejected

**Do not promote the regularized candidate.** Four gradient failures moved from
the first-hour window to the final-hour window. They were not eliminated. No
full-cohort, native, radar or dye run followed this failed development gate, and
production fields remain unchanged.

The same already exposed November 21–December 5, 2026 source window and published
geometry were retained. This is a numerical development experiment, not a new
observation event or an as-issued forecast test.

## What the boundary diagnosis established

At every original coastal triangle touching at least two constrained join/land
edges, we derived the local affine transport family independently from the
exact zeroth and first normal-transport moments and zero divergence. This gave
24 topology-selected triangles at 16 retained times: **384 local cases**.

For at most one remaining degree of freedom, each vertex's squared velocity
gradient is a convex quadratic. Evaluating their stationary points and pairwise
intersections gives the minimum of their maximum. Active subgradients bracket
zero at the reported minimizer. All constraints and minimizers are retained.

None of those necessary local bounds exceeds the existing gradient limit of
twice the same-time control maximum. The largest ratio is **1.07479**. At
triangle 1996, hour zero, the old E4 gradient ratio is **2.33078**, while its
local lower bound is **0.94225**.

This does **not** prove that all local minima can coexist in a globally
continuous streamfunction, or satisfy neighboring-cell tangent and speed
constraints. The local problem relaxes those shared constraints. A failed lower
bound would rule out the local representation; a passing bound only leaves room
for a global solution. Independent Brent optimization, separate Cartesian
gradient solves and Gaussian flux quadrature reproduce all 384 cases, with
maximum gradient disagreement **6.13e-16 s⁻¹** and no gate disagreement.

The complete 1,056 edge-time ledger also separates several possible seam causes:

| Quantity | Retained finding |
| --- | ---: |
| Published bed-depth difference at shared endpoints | Exactly 0 m |
| Published seam bed-depth range, both models | 7.66–68.2 m |
| Seam vertices reaching the coastal 100 m cap | 0 |
| Coast-wide vertices at that cap | 932 |
| Maximum absolute Bay/coast level difference | 0.29219 m |
| Mean Bay-minus-coast level, range across the 16 times | −0.2603 to −0.0906 m |
| Median absolute normal-current difference | 0.04307 m/s |
| Maximum absolute normal-current difference | 0.30512 m/s |

Thus the 100 m carrier cap and a bed-depth mismatch are not explanations for
this shared seam's disagreement. The level disagreement remains a separate
coupling issue; these data do **not** diagnose a vertical datum error. Source
metadata and appropriate water-level observations are needed for that claim.
The historical `coast.toml` description of a 55–80 m seam predates the present
ownership geometry; its numerical range needs documentation reconciliation.

## The one global experiment

We kept the global P2 streamfunction, original geometry, exact boundary moments,
zero added cell divergence and no added land flux. Only its objective changed:

\[
J=\int\left[|q|^2/H_{ref}+\ell_K^2 H_{ref}
\left\|\nabla(q/H_{ref})\right\|_F^2\right]dA.
\]

Here `q` is the correction transport, `Href` is unchanged still-water bed depth,
and `ell_K²` is the mean squared length of the triangle's three edges. The
relative weight was fixed to one before outcomes. It was not swept or fitted to
observations. Penalizing the **correction** gradient preserves zero correction
when boundary mismatch is zero. This is numerical regularization on the mesh
scale, not a new physical viscosity or a coupled momentum solution.

The fixed matrix preserves the original quadratic-time coefficient interpolation.
Actual velocity remains `base + q/H`, with actual time-varying depth in every
physical check. Nine manufactured tests passed before field execution. The
16×16 energy quadrature was retained; its relative matrix difference from 8×8
was 1.20e-8, reported without changing the rule.

| Retained measure | Original E4 | Regularized candidate |
| --- | ---: | ---: |
| Gradient failures / 16 times | 4 | 4 |
| Flux, first-moment, speed or tangent failures | 0 | 0 |
| Maximum gradient / control | 2.33078 | 2.45631 |
| Maximum speed / control | 1.00059 | 1.00073 |
| Maximum tangent jump / control maximum speed | 0.64738 | 0.96703 |
| Matched gradient ratios improved / worsened | — | 8 / 8 |

The original four failures were at hour 0 and fractions 0.25, 0.5 and 0.75 of
its first interval. The new failures are hour 336 and fractions 0.25, 0.5 and
0.75 of interval 335. The full matched table is in `evidence/comparison.json`;
all points and both serialization modes remain in `evidence/global/results.json`.

An independent check of each rejected triangle used separate Cartesian solves
and **125,751 dense points per triangle**. It confirms all four rejections;
the largest disagreement with the analytic extrema is below 4e-18 s⁻¹. The
source and exact retained triangle slices are included.

## Decision and next question

Stop this candidate. Conservation arithmetic and a smoother correction objective
do not by themselves produce an acceptable particle carrier. The next structural
question is whether a globally constrained field can meet all original bounds,
or whether we need a coupled treatment of level, momentum and transport across
the boundary. Neither is demonstrated by this study; no further weight tuning
was performed.

The [earlier exact-mask radar comparison](../coastal_flux_e3/RESULTS.md) still stands: the existing control and
raw remapped WCOFS were weaker than zero-current and exact-24-hour-repeat
references on the relevant supports. This rejected candidate was deliberately
not scored against those observations. A future physically eligible candidate
must face those same controls before dye tests. WCOFS itself assimilates radar,
so such a comparison is not independent of its assimilation inputs.
[NOAA WCOFS description](https://www.tidesandcurrents.noaa.gov/ofs/wcofs/wcofs_info.html)
also describes its joint water-level and depth-integrated-current boundary
forcing; our present transport correction does not reproduce that coupled
hydrodynamic calculation.

## Reproduction and retained evidence

The source archives preserve the exact launched versions, and `evidence/manifest.json`
records source, data and audit hashes. Source inputs stay on compute under the
frozen coastal-current study; no input bytes were changed. Extract each source
archive into a separate directory and run from that directory:

```text
python -m tools.validation.coastal_join_followup.probe HROOT E4_RESULTS NEW_LOCAL_OUTPUT
python -m tools.validation.coastal_join_followup.global_probe HROOT NEW_GLOBAL_OUTPUT
python -m pytest tools/validation/coastal_join_followup -q
```

The global run fails scientific admission while completing technically. The
full-stage option refuses that failed development receipt. Local slices and both
independent audit sources permit numerical checks without downloading the full
forcing series. All evidence assets are below the notebook's 8,000,000-byte cap.

The local diagnostic used 2.818 CPU seconds and approximately 421.3 MB peak
memory; the global development test used 3.761 CPU seconds and approximately
723.5 MB. Both ran under the approved 2-CPU/6-GiB/zero-swap unit limits and the
shared bounded research slice. An operational amendment corrected the slice's
name before launch; the original plan remains. Early test development corrected
a Python test import and a scale-sensitive floating subgradient certificate
before any new field outcome. No physical gate or case was changed.
