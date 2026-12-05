# E3: carry a conservative transport correction into the particle sampler

This is an experimental replacement for the representation used by E1/E2,
not a production change. Its settings are fixed in `plan.json` before any E3
field outcomes. The development cohort is already exposed in earlier work.

Before any E3 field outcome, a sampler-contract review corrected the input
geometry to the **serialized control coast.json** consumed by native, rather
than the unrounded source-series geometry. The probe verifies node/connectivity
order and the existing publication rounding bounds (0.05 m per coordinate,
0.005 m depth), and hashes both serialized geometries. This is recorded in
the declaration; it changes no physics, fixed case, numerical threshold or
observational selection. Earlier staged sources were not run on field data.
The pre-outcome review also fixed the spatial counterflow denominator to the
same Bay-strong mask in both branches (unchanged threshold: 10% of that hour's
largest Bay normal transport). Branch-weak counts are reported separately.

The first field probe (`i3`) passed all 16 declared points. Subsequent review
found that NumPy2 could multiply the right float32 endpoint before widening
it during temporal field interpolation. Both endpoints now explicitly widen
to float64 before arithmetic, matching native. The original attempt is
retained and the corrected operator is rerun with the same physics, cases and
thresholds; this is an arithmetic correction, not a calibrated improvement.

`method.Correction` accepts projected node coordinates, triangles, reference
bed depths, shared join edges and outer-open edges. It solves a continuous P1
streamfunction with `delta_q = (dpsi/dy, -dpsi/dx)`. The transport correction is
constant inside each triangle and its normal component is continuous between
triangles. This is the divergence-free subspace of the lowest-order
[Raviart–Thomas element](https://defelement.org/elements/raviart-thomas.html).
Tangential components can jump; the tests and probe measure those jumps.

The fixed objective is
`sum(area * |grad(psi)|^2 / mean(reference_bed_depth))`. Reference depth is
constant within each triangle and does not change with the hourly water level.
There is no fitted smoothing length. For an oriented edge `a -> b`, with right
normal `(dy, -dx)`, the added integral is exactly `psi[b] - psi[a]`.
Join increments match the difference between the models' exact P1-depth times
P1-velocity product integrals. Land increments are zero; outer-open increments
balance the rest. An affine constraint graph retains boundary cycles explicitly
and rejects incompatible net flux through unsupported holes. One gauge per
connected mesh component removes the arbitrary constant.

This conserves the **added** water flux. The original current and water-level
fields retain their existing continuity errors. Matching an edge integral does
not match its full quadratic normal-flow trace; five fixed locations per edge
report that remaining mismatch and counterflow.

The actual carrier must use `u_base(x,t) + delta_q(x,t)/H(x,t)`. A projection to
nodal velocity is not permitted. `Correction.point_velocity` is the Python
reference for that operation. All participating coast nodes and donor seam
nodes must have finite `H >= 0.1 m`; this prototype does not invent a dry-cell
or wetting model.

The fixed operator makes the correction linear in the boundary forcing.
Native linear interpolation of depth and velocity produces a quadratic
transport product, so each hour interval carries

`psi(t) = (1-a)*psi0 + a*psi1 + 4*a*(1-a)*bubble_left`,

where `bubble_left = psi_mid - (psi0+psi1)/2`. Endpoint and midpoint solves
therefore retain the seam constraints throughout the interval. There is no
extrapolation beyond supported knots. Native storage uses four unquantized
float32 fields, all node-aligned with units `m3/s`:

- `transport_psi_hi`, `transport_psi_lo`
- `transport_bubble_hi`, `transport_bubble_lo`

Each pair decodes as `float64(hi)+float64(lo)`; the low part is computed from
the float64 residual after the high part is rounded. Existing core fields and
views remain byte-identical to the matched control. The correction must be
computed from the exact base fields consumed by the native sampler.

Run analytic tests and the bounded development probe from the repository root:

```sh
python -m pytest tools/validation/coastal_flux_e3/test_method.py -q
python -m tools.validation.coastal_flux_e3.probe HROOT NEW_OUTPUT
```

The probe uses the four fixed E2 development hours and twelve declared
subhour points. It retains all results, including failed gates, in
`results.json`, with source/input hashes in `declaration.json` and solutions
in `solutions.npz`. A successful numerical solve does not automatically pass
the speed, gradient or tangential-jump gates, and passing this development
screen only permits broader evaluation. Radar evaluation must use the actual
point carrier; particle replay must use the same native representation with
explicit crossing/time-step checks.
