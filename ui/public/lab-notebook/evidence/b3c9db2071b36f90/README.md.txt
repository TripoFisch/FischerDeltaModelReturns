# Why a tidal pool stalls near equal levels

The [existing numerical check](../pool_precision_transition_20261230/plan.json) reported six failures when requesting tighter convergence at a single controlled pool. All six were reproduced at their recorded times with the previous state, error message and a separate one-step restart. The new calculation uses only the same BEN boundary sequence and installed gate geometry. It does not use the satellite images.

## What stopped the iterations?

The observed outside stage supplied to the model stayed constant over each failed step. The computed pool level began about 1 to 10 picometres below that value. At these levels the weir near node 258 and three parallel weirs near node 260 are submerged. The other four openings, including both at 449, are dry. All three nodes have the same prescribed level in this isolated calculation.

Each wet device solves the squared law `d |d| = K² h` for outward flow d. Head h is pool level minus boundary level. K is width times the submerged opening depth on the high side, the flow coefficient, count, operating fraction and the square root of twice gravity. The [native derivatives](../../../crates/fdmr-math/src/saint_venant/gate.rs) divide the correction by twice the largest of current flow magnitude, law flow magnitude and 0.001 m³/s. That lower bound keeps a resting open device from causing a singular matrix.

When small parallel flows change direction, this bound can also slow the exchange of flow between openings. The pool can nearly satisfy its total water balance while the individual flows are still changing. At the 40th iteration the largest opening error in the six full steps was about 0.000021 m³/s. The largest error in their sum was only 0.0000000022 m³/s.

The [reduced Newton diagnostic](slopes.py) eliminates each linearized device row algebraically at the imposed stage. It solves for one stage increment and recovers all device increments. It reproduces the six full-step failures and all four successive retries at the first half of each interval. The smallest intervals are one sixteenth as long as the originals. The final pool levels matched exactly, the last corrections agreed to the precision reported by the native solver, and all flow differences were below 5 × 10⁻¹⁹ m³/s. These are failed iterates, never accepted model states.

Two controls separate numerical effects.

- Centering the head and computing the storage change from a local area integral still gave all six failures.
- Omitting the derivative bound at nonzero flow reached the update tolerance in two or three iterations. Only three full intervals met the independent flow and storage targets. At exact rest this unguarded matrix is singular. A global removal of the bound would be unsafe.

## Checking the scalar balance

Use outward flow d for each weir and inward total Q for the pool. With step length dt, previous inflow Q₀ and weight θ = 0.6, the [pool equation](../../../crates/fdmr-math/src/saint_venant/mod.rs) becomes

```text
R(h) = V(boundary + h) − V(previous)
       + dt [θ sum(d(h)) − (1 − θ) Q₀] = 0
```

The [native volume](../../../crates/fdmr-math/src/saint_venant/section.rs) integrates the piecewise linear surface area. The tests reject a bracket that crosses a change in active, submerged or capped devices. Within the ±8 cm bracket, volume is strictly increasing and each active flow is increasing, so the root is unique. The [independent reference](equilibrium.py) uses 64 decimal digits of precision and the same input floats. It integrates the curve over the exact local interval. The [comparison](balance.py) uses three other methods.

1. Ordinary bisection directly on the absolute stage. Each gate law must match the native function exactly. Even adjacent representable levels can leave a sizeable flow discrepancy near equilibrium.
2. Monotone bisection on the local head. Stage differences and the local integral are evaluated before rounding back to absolute level.
3. A safeguarded Newton calculation with h = s |s|. Device flow becomes a smooth function of s on each side. At zero the active devices still provide a nonzero slope. A step outside the bracket falls back to its midpoint.

| Test group | Ordinary stage | Local head | Signed square root |
| --- | ---: | ---: | ---: |
| Six interrupted full steps | 0/6 | 6/6 | 6/6 |
| Six smallest retries | 0/6 | 6/6 | 6/6 |
| Eleven manufactured controls | 7/11 | 11/11 | 11/11 |

Passing requires less than 10⁻⁸ m³/s of discrepancy in every device, opening and net flow, and less than 10⁻⁶ m³ of water imbalance. Each count is a numerical comparison, with overlaps across the retried steps. For the full steps the signed square root needed at most three iterations. The maximum full-step opening discrepancy was below 7 × 10⁻¹⁵ m³/s and the maximum water discrepancy was below 3 × 10⁻¹³ m³.

Rounding the solved stage back to a single double and then reevaluating flows can reintroduce an opening discrepancy up to 1.75 × 10⁻⁷ m³/s on the six full intervals. A stable local reference should preserve the solved flow and its head difference. The correct discrete solution reversed flow in all six intervals. This alone does not establish a real current reversal.

## Limits and reproduction

The reduced problem has one reservoir with parallel devices, a prescribed common boundary and no channel dynamics. A general network can connect different levels, have gates crossing their crests, impose restrictions by direction or couple additional unknowns. This experiment makes no change to the installed solver, its tolerance or the pool geometry.

Use the project environment, native extension and source receipts in [the plan](plan.json) and [native replay](states.json). From the repository root supply a private temporary directory for the generated pool input. Run

```bash
D=tools/validation/hope216_equilibrium_20261230
TMPDIR="$SCRATCH" python -B "$D/verify216.py"
```

[The verifier](verify216.py) checks input identities and reruns all three phases. The [retry evidence](slopes.json), [root comparisons](balance.json) and [checks](checks.json) retain unsuccessful cases. Different builds can change a binary digest or last-place rounding. The replay requires the recorded native build for exact comparison.
