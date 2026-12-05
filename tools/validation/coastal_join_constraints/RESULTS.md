# Hard-constrained P2 coastal join: both baseline choices rejected

Both P2 transport candidates passed the original 16-point development screen,
including independent continuous spatial checks. Both failed the subsequent
337-hour construction stage. Neither proceeded to fractional full-window checks,
radar scoring, native particle integration or candidate dye runs. Nothing here
is a deployed physical improvement or a demonstrated forecast improvement.

| Fixed baseline beneath the conservative increment | Original energy solution already admissible | Constrained Solved | AlmostSolved, rejected | PrimalInfeasible | Independent necessary gradient ratio at hour 268 |
|---|---:|---:|---:|---:|---:|
| Existing coastal correction | 224 | 76 | 36 | 1 | 2.5826221543 |
| Raw remapped WCOFS replacement | 254 | 58 | 24 | 1 | 2.4491186307 |

Every row totals 337 hours. The unchanged engineering cap is **2.0 times the
same-time original control's maximum velocity-gradient norm**. Replacing the
legacy correction reduces the necessary local ratio, but does not pass it.
The two development screens use the same exposed dates; they are not independent
validation events.

## What was actually tested

The globally shared P2 streamfunction gives a piecewise affine transport
increment `q = (psi_y, -psi_x)`. Particle velocity would be `u_base + q/H`, using
actual time-varying depth. The affine constraint family fixes exact zeroth and
first transport moments on every Bay/coast join edge, zero added land-normal
transport and zero added cell divergence. Remaining degrees of freedom minimize
the original fixed energy integral, subject to hard speed, gradient and interior
tangent-jump constraints. An analytic rational spatial separator enforces the
whole triangle; no weights or observation-fitting sweep was performed.

The raw-base follow-up was separately frozen after the existing correction's
absolute continuity damage was identified. It removes that correction rather
than stacking another one on top. It retains the **original control-reference
caps**; raw-reference ratios are descriptive only. Zero divergence of the new
increment preserves the raw field's remaining continuity residual. It does not
close the complete water budget or reconcile independently supplied levels.

## Decisive local evidence

At hour 268, `2026-12-02T04:00:00Z`, triangle 1996 has two join edges. Its
approximate centroid is longitude -122.945420, latitude 38.026873, on the
northwestern offshore mesh boundary, not the Golden Gate throat. The sides are
663.23, 577.26 and 1199.45 m; area is 94,649 m². The longest edge divided by the
shortest altitude is 7.60. Actual depths at its vertices are approximately
14.32, 9.19 and 7.83 m. Exact serialized coordinates, source traces, edge moments
and depth values are retained in the evidence.

An independent Cartesian calculation imposes only the two edge moments and
zero affine-transport divergence, relaxing global continuity, speed and tangent
constraints. This leaves one free scalar. It finds the analytic minimum of the
largest vertex gradient norm and verifies the active subgradient condition.
Even this relaxed necessary bound exceeds 2.0 for both baseline choices. The
test is evaluated with the original cap and the inward numerical margin; neither
passes. Floating-point conic dual evidence supports the finding but is not
presented as an exact symbolic infeasibility proof.

This is an incompatibility of this P2 representation, retained boundary moments
and engineering gradient screen. **It is not proof that the real ocean flow is
physically impossible.** The factor-of-two screen is not a natural law. A richer
cubic representation is a separately declared subsequent study.

## Failures retained rather than hidden

The original control full run executed all 337 hourly tasks, but strict JSON
serialization failed on the infeasible solver's nonfinite objective. Its 336
completed task receipts, failed conic system and returned arrays remain intact.
An exact replay of hour 268 reproduced its `PrimalInfeasible` status and returned
arrays bit for bit, recovering the missing status without repeating the cohort.
The proposed serialization-only full repeat was not performed.

The first raw development run finished all 12 construction tasks but its final
JSON write failed on a NumPy boolean. A serialization-only retry retains both
attempts and proves all 12 coefficient arrays identical. It did not alter model
equations, optimizer settings, masks or gates. The raw full run then retained all
337 receipts normally. One diagnostic stdout label says “rejected_almost_solved:
25”; the detailed table correctly contains 24 AlmostSolved plus one
PrimalInfeasible. The public summary uses the detailed statuses.

## Reproduction and scope

Download `evidence/manifest.json` and both `p2-rejection-evidence-01.tar.gz` and
`p2-rejection-evidence-02.tar.gz`. Extract both into an empty directory, place
the manifest there, then run:

```sh
python source/reproduce.py .
```

Python, NumPy and SciPy are sufficient. This verifies every public payload hash,
both complete hourly status tables, both decisive local bounds and the retained
dual-certificate arithmetic. It needs no network, radar data or conic optimizer.
The exact executed source archives, plans, development arrays/audits, operational
failure logs and both decisive hour-268 conic systems are included. Full source
field reruns additionally need the frozen input archive identified by SHA-256
`300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c`.

All other large conic systems and full hourly coefficient arrays remain on the
compute server, with a complete hash inventory in the public bundle. The compact
bundle proves the rejection; it does not pretend to rerun every global solve
without those source fields. Every public file is below 8,000,000 bytes.

Resource controls were at most four CPU equivalents, 10 GiB RAM, zero swap and
one numerical thread per worker in `fdmr-research-hour.slice`. Packaging used
one CPU and 2 GiB. The production runner and CFD workloads were not modified.
