# Timing of storage along a tidal reach

The two alternative calculations address different approximations in the [earlier shear study](../turner_shear_20261230/README.md). Both keep the same boundary controls, five-minute steps, stage and flow gauge coordinates, missing-data masks, pressure correction and quarter-hour projections. All seven starts had already been used for development. The work uses hindsight. It supplies no new issued forecast or competitor result.

## Where water is stored

A reach of length L and width W stores C = L W / Δt units of flow per metre of level change. Splitting that storage equally between the two ends gives endpoint coefficients C/2. Integrating the product of two linear shape functions over length gives diagonal C/3 and off-diagonal C/6. We take the difference at the original simulated end levels and apply the integrated matrix to the pressure corrections. The change at the first end due to the original water is minus C/6 times the change in the end-to-end level difference. The second end takes the opposite change. Their sum is zero. The sign reverses when the channel orientation reverses.

## How water accelerates as the channel fills

Write the through flow as Q and the instantaneous difference between the two end flows as S. The linear discharge profile Q + (1/2 − x) S along normalized distance x has mean square Q² + S² / 12. Its second term adds M / 12 times the change in S to the head seen at each end, where M = L / (g A Δt) and A is the cross section. This describes longitudinal motion during storage. It does not attempt to resolve a vertical jet.

Let z be the internal level correction and h the mean correction at the two ports. The new flow into storage equals the original S₀ plus C times the change in z. Eliminating the new storage rate gives

    δS = C / (1 + C M / 12) × (h − zprev − M / 12 × (S₀ − Sprev))
    znew = zprev + δS / C

Half of δS enters at each port. Sprev includes the correction, initialized at the first original rate. The test retains end pressure as the reported stage and uses the flow interpolation of the earlier comparison.

## Checks and scope

For each five-minute step independently reconstruct the signed end flows. Require free junctions and the total boundary balance to close within 1e-7 m³/s. The added dynamic pressure times S telescopes to the change in M S² / 24 and a nonnegative implicit loss M (ΔS)² / 24. Sum that work alongside the energy check for shear. The storage distribution test has no such additional kinetic term. Its two-by-two storage matrix is positive definite. Neither check establishes the energy accuracy of the supplied forcing.

The first manufactured reversal tests found that three damped responses had not fallen below 1e-8 after 300 steps. The test now checks continued decay at that point and the unchanged tolerance at 600 steps. It tests symmetry and no artificial change under steady conditions. Turning both changes off on a reach must recover its original half-area law.

The [station scores](table.txt) include a substantial peak level change at a junction outside the immediate station set. The [separate regime study](../turner_storage_scope_20261230/plan.json) keeps all flows and stations but restricts the storage formula. A numbered channel must have both end speeds, divided by the shallow water wave speed, below one throughout that start. Both speed and depth use the original mean section. An additional screen requires all immediately connected channels to pass as well. These are diagnostic geometry and regime checks. They cannot be applied in advance using later flows. The [peak labels](../turner_storage_scope_20261230/labels.json) identify the two unnumbered connections to the Cosumnes. This comparison does not establish that either actual river reach is supercritical.

## Reproduction

Use the project Python, NumPy, SciPy, native module, trusted W and X and the station archives in the [earlier instructions](../turner_shear_20261230/README.md). The scoring script validates the water digest before loading. Raw arrays stay out of these results. Run the following commands from the repository root.

```sh
D=tools/validation/turner_shear_20261230
F=tools/validation/turner_routes_20261230
R=tools/validation/turner_storage_scope_20261230
T=tools/validation/delta_turner_transient_20261230
P=tools/validation/delta_turner_pressure_20261230
M=tools/validation/delta_turner_maps_20261230
export W X OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/$F:$PWD/$D:$PWD/$P:$PWD/$T:$PWD/$M:$PWD/python:$PYTHONPATH"
python -m pytest -q "$F/test_routes.py" "$D/test_shear.py" "$T/test_transient.py" "$P/test_pressure.py" "$P/test_banks.py"
dates="08-19 09-03 09-18 10-03 10-18 11-02 11-19"
a=$(mktemp -d)
b=$(mktemp -d)
python "$F/storage_replay.py" "$a" $dates
python "$R/check_regime.py" "$b" $dates
python "$R/labels.py" "$b" $dates | cmp "$R/labels.json" -
for d in $dates
do
    cmp "$a/$d.json" "$F/$d.json"
    cmp "$b/$d.json" "$R/$d.json"
done
python -I "$D/review.py" "$F" | cmp "$F/table.txt" -
python -I "$D/review.py" "$R" | cmp "$R/table.txt" -
```

The last two commands work without private inputs. The two sets of seven replays and their tables repeated exactly on the compute guest. Different numerical libraries can change the last digits.
