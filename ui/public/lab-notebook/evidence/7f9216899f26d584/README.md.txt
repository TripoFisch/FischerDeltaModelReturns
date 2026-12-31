# Two ways of counting the transfer from the Delta

The 01:15 UTC issue on 31 December 2026 contains the original Bay vector field and two separate Delta discharges. The first experiment delivered a private optional velocity correction to pass the Sturgeon discharge change into the Bay and coast. This study asks how that *change* behaves if depth and normal velocity both vary along an edge.

## Why the baseline matters

At a fully wet edge with end depths a and b, end velocities u and v and length L, the midpoint volume rate is L(a+b)(u+v)/4. The exact integral of a linearly varying depth times a linearly varying velocity adds L(a-b)(u-v)/12. The two are equal at constant depth or constant normal velocity. The pressure response is an increment on an existing vector field. Closing that increment under either formula cannot erase the reference field’s original discrepancy.

Positive signed residual means the Bay mesh received more water than its matching network supplied. Each number below is m³/s. RMS is the square root of mean squared residual. Net sums the 25 channel residuals at each hour before calculating RMS. Per mouth treats each channel and hour as one pair.

| Field and convention | Signed mean net | RMS net | RMS per mouth |
| --- | ---: | ---: | ---: |
| Reference, midpoint | −1.042 | 1.929 | 0.261 |
| Reference, integrated | +38.560 | 134.852 | 18.416 |
| Optional FDF1, integrated | +38.533 | 134.840 | 18.412 |
| New profile, integrated | +38.560 | 134.852 | 18.416 |
| Optional FDF1 change alone, integrated | −0.02670 | 0.29470 | 0.04975 |
| New profile change alone, integrated | −0.00000273 | 0.00007055 | 0.00001321 |

The large inherited difference has a physical location. The worst four reference mismatches under the integrated rule occurred on channels 434, 281, 300 and 51. Their respective RMS values are 68.735, 48.833, 31.071 and 16.319 m³/s. The signed channel list and both velocity conventions are in [signed.json](signed.json). The original vectors are compared under two interpolation assumptions. These discrepancies cannot identify the more realistic flow without independent measurements.

## Reproduction

Use the immutable 20261231T0115Z issue and its original versions/ours tree as CYCLE. MODEL is the matching source with the optional velocity patch, the precision guard and the [preceding audit](../delta_bay_coupling_20261231/README.md). WORK must be a separate empty directory with room for a private publication. The publication fixture never activates a real forecast. Raw issue data, publication tokens and observations are excluded. The audit ran on Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1 and Clarabel 0.11.1 with the project’s existing model and plugin dependencies.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$MODEL/python:$MODEL/tools/validation/delta_bay_coupling_20261231"
cd "$MODEL/tools/validation/delta_bay_coupling_20261231"
python publisher.py "$MODEL/regions/sf-bay-delta" "$CYCLE" "$WORK/on" "$WORK/on.json" --native --currents
cd "$MODEL/tools/validation/delta_bay_linear_depth_20261231"
PROPOSED="$WORK/on/staged"
python judge.py "$CYCLE" "$PROPOSED" "$WORK/results.json"
python cell_trial.py "$CYCLE" "$PROPOSED" "$WORK/elements.json"
python hybrid.py "$CYCLE" "$PROPOSED" "$WORK/hybrid.json"
for step in limited neighbors profiles halves tangents ports
do
  python screen.py "$step" "$CYCLE" "$PROPOSED" "$WORK/$step.json"
done
python signed.py "$CYCLE" "$PROPOSED" "$WORK/signed.json"
python check.py
```

The last command can also run against included result files without a forecast archive. It checks the wet integrals and polynomial coefficients and verifies the decision from the archived numbers. Different linear algebra builds can affect the final digits. The early stress failure in [unbracketed.json](unbracketed.json) belongs to the predecessor before its float32 guard. It is retained for audit and is intentionally excluded from reruns with the corrected writer.

## Reading the files

* [PLAN.md](PLAN.md) and [ROUNDING.md](ROUNDING.md) cover the shared nodal field and float32 readback in [results.json](results.json). The one-vector-per-vertex alternatives failed at least one gate. The 84-fold and 566-fold peak increases are changes in the pressure response relative to the control, not increases in ambient sea currents.
* [TRIANGLES.md](TRIANGLES.md) and [elements.json](elements.json) test independent tangential velocities in adjacent triangles, constant normal transfer per face, a smooth quartic profile and a flux-only limit. The quartic profile passed the original volume checks while allowing opposite flows through one wall at different locations.
* [HYBRID.md](HYBRID.md), [hybrid.json](hybrid.json) and [limited.json](limited.json) separate land and open edges and constrain excessive corner velocities. [NEIGHBORS.md](NEIGHBORS.md), [neighbors.json](neighbors.json) and [profiles.json](profiles.json) extend the correction and restore the depth-weighted transfer. A total-velocity sign constraint remained infeasible at four hours.
* [HALVES.md](HALVES.md) and [halves.json](halves.json) partition each interior face into two control volumes. [TANGENTS.md](TANGENTS.md) and [tangents.json](tangents.json) impose a convex bound on the velocity polynomial everywhere. [OPEN.md](OPEN.md) and [ports.json](ports.json) allow a zero-integral profile change at a fully wet physical inlet or outer ocean edge when a purely tangential change is insufficient. Just one hour required this at a coastal outlet, with no additional sign reversal there.

The exterior test is on the added velocity field at the common stored hourly anchors. Errors must be within 0.01 m³/s plus two parts per million per channel, shared edge and open total, and within 0.01 m³/s per wall face. The independent half-face criterion applies the same absolute-plus-relative tolerance to each internal half of the **total** field. A shared interior trace can change while both half-face discharges remain the same. The strict unchanged endpoint criterion remains failed. The two new counterflow intervals were each shorter than one metre and had less than 0.001 m³/s of opposing flow. Two prior reversals disappeared. A shifted reversal elsewhere can still cause opposite signs on a short part of a face. The maximum opposing transfer in the final Bay run was 0.102 m³/s. No measurement accuracy threshold was assumed for these numbers.

The final report’s `half_volume_pass` is the separate finite-volume hypothesis. `both_budget_and_state_pass` retains the earlier unchanged-interior criterion. The pre-profile fields under `limiter` include any drift before restoration. `max_half_residual_m3_s` measures the final two-half reconstruction. `max_affected_hour_ratio` bounds the full velocity polynomial on every modified element after lifting. `largest_hourly_peak_ratio` covers the reconstructed vertex speeds. The global energy comparison uses density-normalized perturbation energy, with wet depths clipped at vertices on partly exposed cells. Quadrature integrates the higher-order additions on fully wet cells. Dry and critical-state checks apply to the mesh vertices with an extra gravity-wave-speed bound where profiles are active.

## Decision

Keep this as a research representation. No current FDF1 file carries these triangle coefficients. The browser, particle and tracer operators would each need a compatible interpolation rule and independent testing. The study does not verify salt, heat, biology, water levels, real current accuracy, an intervening quarter hour, or an independent issuance. The next physical question is how to reconcile the inherited water budget with the reference vectors while retaining the original fields as controls.
