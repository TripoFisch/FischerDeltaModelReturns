# E4 development result: conservative, but rejected for local gradients

The fixed16-point development probe failed four gradient checks. Do not advance
E4 to the full cohort, native integration, particle replay or production. All
cell/shore/normal-flow and both seam-moment checks pass, as do speed and tangent
jump checks. Conserving the budget alone does not make this a suitable carrier.

The method was frozen at08:14:40UTC on5December2026, before any E4 field outcome
and before the later E3 radar result was received. The same already exposed
November21–December5 source and exact published geometry were used. There is no
independent event, observation calibration or forecast test here.

| Failed time, hours after origin | E3 gradient/control | E4 gradient/control | E4 worst triangle |
| --- | ---: | ---: | ---: |
| 0 | 1.02607 | 2.33078 | 1996 |
| 0.25 | 1.02638 | 2.10657 | 1996 |
| 0.5 | 1.02663 | 2.08769 | 1586 |
| 0.75 | 1.02683 | 2.09619 | 1586 |

The unchanged limit is2. E4's maximum gradient is higher than E3's at all16
matched development times. Its maximum tangent jump improves at15 times and
worsens at one; the largest jump/control-speed ratio is0.64738, below the limit1.
Its analytic maximum speed/control ratio is1.00059349, below the limit2. These
are numerical comparisons, not observed current errors. The entire16-point
table is in [results_summary.json](results_summary.json), and both precision
modes and every ledger are in [the full result](evidence/results.json).

Maximum serialized residuals are2.55e-11m³/s for the zeroth seam moment,
2.37e-11m³/s for its centered first moment,1.09e-11m³/s for cell flux,
5.12e-13m³/s for shore flux, and5.48e-11m³/s for interior normal traces. These
are substantially below the unchanged0.01m³/s tolerance. The8×8 versus16×16
energy-assembly relative norm difference is6.32e-9. This gives no reason to tune
the declared quadrature or acceptance thresholds.

The mesh contains1,217 vertices,3,459 unique edges and4,676 P2 coefficients on
2,243 original triangles. Continuous quadratic streamfunctions allow five local
linear-transport degrees of freedom per triangle. At E3's two-join-edge failure
triangle, matching two moments on each join leaves one local transport degree
of freedom, compared with none in E3. That additional freedom does not guarantee
smaller gradients, and this run demonstrates the limitation. E4 changes the
representation, first-moment constraints and consistent energy together; the
outcome is not an isolated causal estimate of polynomial order alone.

No complete pointwise quadratic seam match or smooth tangential field is claimed.
The residual quadratic trace, all five fixed spatial trace samples and the same
Bay-strong comparison mask are retained. Continuous speed/gradient maxima use
analytic edge stationary polynomials evaluated in floating point, not certified
interval arithmetic. Seven manufactured tests verify polynomial reproduction,
moments/orientation, conservation, positive-definite reduced energy, quadrature,
quadratic-time serialization, unsupported cycles, extrema and the actual probe
operator. They pass; the real-field gradient failures remain.

An [independent check](evidence/independent-gradient-review.json), using separate
two-by-two gradient solves and125,751 dense points per failed triangle,
reproduces all four rejected ratios to1.1e-18 absolute gradient difference. Each
maximum occurs at a vertex. The failures therefore do not depend on the
stationary-root search. Its [source](evidence/independent-gradient-review.py) and
[retained input slices](evidence/failed-triangle-slices.json) are included.

The compute unit completed successfully at08:21:27UTC, but scientific acceptance
failed. It used3.208972 CPU seconds and502,784,000 bytes peak memory, under the
actual1CPU/2GiB/zero-swap/300-second limits. No service, production field or
deployment changed. The frozen source archive is
`b7d1167d67db3179154d7e4393b445293f0da2b2b47467e5b444681d6ba73e00`;
the plan is `b5c8a6764115aaa43789dd2095708b646ce4db8f941aa53f850276c4d5d58936`.

Reproduce by extracting [source.tar.gz](evidence/source.tar.gz), verifying its
[source manifest](evidence/source-manifest.json), and running:

```text
python -m tools.validation.coastal_flux_e4.probe FROZEN_COASTAL_INPUT_ROOT NEW_OUTPUT
python -m pytest tools/validation/coastal_flux_e4/test_method.py -q
```

The input root contains the exact hashed series and serialized geometries listed
in [declaration.json](evidence/declaration.json). The complete coefficient arrays
are retained in [solutions.npz](evidence/solutions.npz). [execution.json](evidence/execution.json)
and [launch.json](evidence/launch.json) preserve the bounded command and readback;
[manifest.json](evidence/manifest.json) identifies every evidence asset. No failed
field attempt was discarded and no second E4 candidate was run.
