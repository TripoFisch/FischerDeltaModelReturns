# How quickly should a nearly full pool settle?

The [earlier numerical test](../hope216_equilibrium_20261230/README.md) found that a tighter numerical solution still produced a reversal. The same forcing and geometry allow an independent continuous calculation. This test holds the exterior level fixed for one step and follows the installed instantaneous weir law. It cannot predict unmeasured real currents.

## Physical limit

For signed head h between the pool and exterior, let x = √|h|. Over the tested range all active devices stay submerged and none reaches its height limit. All outlets see the same outside level. Outward flow magnitude is

```text
Q = x (c + d x²)
```

The coefficients sum the widths, opening depths, counts, directional settings and discharge coefficients of all active devices with the gravity factor. When the outside is higher, its depth sets the flow area and d = 0. When the pool is higher the area increases with head. The surface area of the basin on each tabulated segment is A = a + b x². Storage conservation gives elapsed time from x₀ down to x₁ as

```text
elapsed = integral from x₁ to x₀ of 2 (a + b x²) / (c + d x²) dx
```

The [closed-form implementation](relax.py) splits the integral at area-table knots. For d = 0 this integrates a polynomial. For d > 0 the integral is the sum of a linear term and an arctangent term. Inverting the time integral gives the exact state for this physical idealization. Once x reaches zero no water crosses the submerged devices. Simpson quadrature checks elapsed time and integrates the signed water flux separately.

## Why an overshoot appears

Sturgeon uses the previous inflow with weight 1 − θ and the new inflow with weight θ. At the equilibrium level the new inflow is zero. Because the single-step balance increases strictly with pool level, the step predicts an overshoot exactly when the following holds for a prior flow directed toward equilibrium.

```text
(1 − θ) dt |previous inflow| > |volume at equal levels − previous volume|
```

[All 23 test intervals](trajectories.json) matched this condition in all three discrete calculations. They comprise six interrupted full steps, the corresponding first short attempts at one sixteenth of their length, and eleven controls. These are repeat calculations on overlapping cases.

The continuous solution moved 6.8 to 61.2 millilitres in the six full intervals and settled after about 8 to 24 milliseconds. The boundary stayed constant. The weighted calculation at θ = 0.6 overshot in every one of those intervals and in the six shorter attempts. Recomputing the old flow from the rounded initial level gave the same sign pattern. At the end of the full step the stored-flow calculation predicted outward flows of about 1.1 to 3.4 litres per second. Its **net volume error** was only 3 to 27 millilitres. An endpoint flow can therefore suggest a misleading reversal even when the total water error is tiny.

Taking the absolute value of each weighted term before adding them gives 0.10 to 0.90 cubic metres on those same steps. This is a measure of cancellation. It does not measure actual transport, the movement of tracers or any gross volume processed by Sturgeon.

## A different time rule has a cost

The [fully implicit diagnostic](trajectories.py) uses only the new flow. It prevented overshoot in every case. The two ordinary controls began 2 centimetres above and below exterior level and took about 18 minutes to equilibrate in the continuous calculation. Over a 150-second interval the absolute storage errors were

| Initial pool level | Existing θ = 0.6 | Fully implicit θ = 1 |
| --- | ---: | ---: |
| 2 cm lower | 421 m³ | 1,991 m³ |
| 2 cm higher | 436 m³ | 2,077 m³ |

Both errors decreased under successive time-step halving through 32 substeps. The original weight retained the smaller error at every refinement. A change of weight across the whole network would have a clear downside in these controls. The experiment leaves all operating choices unchanged.

These are numerical limits of a single fixed-stage storage model. Water inertia, unequal outside levels and variable forcing need separate support. Gauge rounding and stage interpolation can easily exceed the starting level differences. No measured millisecond dynamics are claimed.

## Reproduction

Keep the [prior numerical study](../hope216_equilibrium_20261230/README.md) beside this folder. Use its project environment, recorded inputs and an existing private temporary directory. From the repository root run

```bash
D=tools/validation/hope216_settling_20261230
EQ=tools/validation/hope216_equilibrium_20261230
TMPDIR="$SCRATCH" PYTHONPATH="$PWD/$EQ:$PYTHONPATH" python -B "$D/verify216.py"
```

The [registered plan](plan.json) identifies the inputs. The [verification script](verify216.py) checks the source files, sign criterion, numerical bounds, exact rest, and time refinement against [the original results](checks.json). No new observations or operational changes are involved.
