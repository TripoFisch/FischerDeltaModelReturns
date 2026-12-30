# Follow the full approach to a fixed exterior level

The [previous test](../hope216_pooltransfer_20261230/README.md) kept an approximate update until the instant at which an isolated pool reached equilibrium. The sudden change to the exact solution created an artificial jump in transferred water. This diagnostic integrates one continuous path for every eligible interval. It compares the result against the same published analytical controls and checks whether subdivision changes the answer.

## Restricted calculation

The calculation is for a single uniform-area reservoir with a submerged weir or fixed orifice and a fully prescribed, constant exterior stage. An explicit support check is required for the entire interval. It excludes connected dynamics, changing operation, conflicting incoming flow, missing support, additional forcing, change of opening regime and unsupported geometry. The [earlier exclusions](../hope216_pooltransfer_20261230/local_event.py) remain in force.

The [integration](continuous.py) uses x, the square root of the absolute difference in levels. Let A be the reservoir surface area and K the flow magnitude divided by x, with its finite limiting value at rest. The device law determines K from the opening geometry and direction. Integrating 2 A / K from a proposed end value of x back up to the initial x gives elapsed time. Eight-point Gaussian quadrature estimates this integral. A monotone bracket finds the remaining difference for a short interval. For a longer interval the trajectory reaches zero difference and stays there.

The same quadrature independently sums the signed water transfer over elapsed time. That volume must match the change in storage. Zero endpoint flow can coexist with nonzero integrated exchange. Each subsequent part receives the previous signed local head and end flow. Rounding back through two absolute levels can lose information about very small differences.

## What changed at the former jump?

One control has an orifice and starts 2 cm below the fixed exterior level. Extending its duration from 99.9 percent of the settling time to 100 percent moved the following additional water.

| Method | Additional volume |
| --- | ---: |
| Earlier event-only update | 443.931607 m³ |
| Independent analytical path | 0.020000 m³ |
| Continuous calculation in one, two or eight parts | 0.020000 m³ |

The largest discrepancy in this change across all 18 near-arrival pairs was below 8 × 10⁻¹² m³. The comparison includes both directions of flow.

## Complete checks

The [test runner](compare_paths.py) uses all 207 synthetic intervals from the [prior matrix](../hope216_pooltransfer_20261230/matrix.json). Each interval advances in one, two and eight parts. These 621 calculations share inputs. Sixty-three of the original intervals use fixed durations of 75, 150 and 300 seconds. All 14 native weir-law checks and 19 unsupported-input refusals were retained.

| Maximum discrepancy across all partitions | Absolute size |
| --- | ---: |
| Integrated volume against the analytical solution | 2.92 × 10⁻¹¹ m³ or less |
| Storage balance | 7.28 × 10⁻¹² m³ or less |
| End flow against the analytical solution | 1.43 × 10⁻¹⁴ m³/s or less |
| Level against the analytical solution | 2.78 × 10⁻¹⁷ m or less |
| Volume from subdividing a single step | 2.92 × 10⁻¹¹ m³ or less |

These are numerical discrepancies, far below the precision of any field evidence in the study. All cases are constructive tests. The equations assume an instantaneous dependence of flow on head. Real inertia, small unobserved changes of exterior level and interacting flows through multiple connections remain unresolved. No transient field data were used.

Keep this method as an offline reference for eligible trajectories. The test does not establish that the support assumptions hold for an operational step. A general implementation would also need to preserve the time-integrated signed water exchange for connected transport, expose the correct final state and refuse unsupported cases without changing the existing solve.

## Reproduce offline

Use the project Python environment and earlier studies. From the repository root run

```bash
D=tools/validation/hope216_poolpath_20261230
EQ=tools/validation/hope216_equilibrium_20261230
REL=tools/validation/hope216_settling_20261230
TR=tools/validation/hope216_pooltransfer_20261230
PYTHONPATH="$PWD/$TR:$PWD/$REL:$PWD/$EQ:$PYTHONPATH" python -B "$D/verify216.py"
```

The [plan](plan.json) lists the input identities. The [verifier](verify216.py) reconstructs the [individual comparisons](paths.json) and the [summary and edge controls](checks.json). It checks the earlier refusals and native law before evaluating the candidate. Each volume, head and flow field in the partition comparisons gives the signed discrepancy from the analytical reference, while the net field gives the integrated candidate volume.
