# Vertical velocity and the timing of Delta currents

The shear response reduced flow error in every one of 35 station and start comparisons. It failed the October direction test at Turner and worsened reported water level there. No production formula changed.

## Hydraulic response

Use the incident forcing of the [seven open transient replays](../delta_turner_transient_20261230/README.md) unchanged. Each reach has mean wetted area A, hydraulic radius R, length L, surface width W and Manning roughness n. The discharge driving the response is the average of its two end flows. At 300 second spacing the momentum coefficients are

- M = L / (g A Δt)
- D = 2 n² L mean(|Q|) / (A² R^(4/3))

For the mean velocity U, the ideal normalized profile U + (u* / κ) (1 + log(z/H)) on 0 < z < H has mean U. The second moment exceeds the square of its mean by (u* / κ)². Using the Manning friction velocity ratio u* / |U| = sqrt(g) n R^(-1/6) yields a dimensionless excess b. This trial uses that shape as a kinetic energy correction to inertance. It is an approximation. The full Manning coefficient includes contributions other than skin friction. No measured vertical profiles enter the calculation.

The primary calculation gives a memory state P the response rate π² K / H² with K = κ u* H / 6, H = A / W, κ = 0.4 and u* from mean absolute flow. The coefficient a is the implicit weight rate Δt / (1 + rate Δt). At zero friction velocity the shear state stays fixed. The comparison sets a to one. The identity sets b to zero. At each time step solve the two equations together with head and flow changes h and q. B is the incidence matrix, positive on the upstream side. The capacity C holds half the surface of each attached reach per unit time.

    Pnew = Pold + a (Q + qnew - Pold)
    M (qnew - qold) + D qnew + b M (Pnew - Pold) = Bᵀ hnew
    C (hnew - hold) + B qnew = 0

Start P at the baseline flow and both corrections at zero. Prescribe zero boundary perturbation. Multiplying the added head by total flow and summing gives a stored energy change proportional to b M (Pfinal² − Pinitial²) / 2 plus nonnegative loss b M a (1 − a / 2) (Q + qnew − Pold)². This includes numerical damping and is not a measured turbulent flux. Density is 1,000 kg/m³ for the gigajoule diagnostic. This test addresses the **added** law. It cannot establish the energy budget of the entire forced system.

## Comparisons and limits

Use the [original observation filters](../delta_turner_maps_20261230/README.md) and the previous quarter-hour station projection. The new identity reproduces all reported baseline station and pulse results within rounding. The attempts use identical measured times throughout. Empty stations have no score. The last observation reference uses timestamps with no assurance of real-time receipt. No matching DSM2 forecast is introduced. The calculations change flow only in the experiment. They do not advance a tracer or recompute the source tag that selects October quarters.

The [table](table.txt) shows every pooled result. The [separate uncertainty check](../turner_shear_guards_20261230/summary.json) first matches all three level clocks, dropping quarters without a common reading. It also tests a one-centimetre change in the amplitude of the observed 745-minute tide, holding phase fixed. Stage errors remove the mean within each evaluated window. The indicated clock scenario uses the label an hour earlier on the first five dates only. See the [independent rating check](../delta_turner_gauge_20261230/rating.md). This sensitivity cannot replace the actual scored record.

## Reproduction

Use the project Python including NumPy, SciPy and native bindings. W and X must be the trusted local collections described in the [replay guide](../delta_turner_transient_20261230/README.md). Never deserialize an unknown cache. The aggregate review alone needs only Python.

```sh
D=tools/validation/turner_shear_20261230
U=tools/validation/turner_shear_guards_20261230
T=tools/validation/delta_turner_transient_20261230
P=tools/validation/delta_turner_pressure_20261230
M=tools/validation/delta_turner_maps_20261230
python -I "$D/review.py" | cmp "$D/table.txt" -
export W X OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/$D:$PWD/$P:$PWD/$T:$PWD/$M:$PWD/python:$PYTHONPATH"
python -m pytest -q "$D/test_shear.py" "$T/test_transient.py" "$P/test_pressure.py" "$P/test_banks.py"
out=$(mktemp -d)
python "$D/shear_score.py" "$out" 08-19 09-03 09-18 10-03 10-18 11-02 11-19
python "$U/guard.py" "$out"
for d in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    cmp "$out/$d.json" "$D/$d.json"
done
cmp "$out/days.json" "$U/days.json"
cmp "$out/summary.json" "$U/summary.json"
```

All nine results repeated byte for byte on the same guest. Numerical libraries may affect the last digits on another machine.
