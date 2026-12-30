# Can the current avoid the apparent bottleneck?

After widening the mapped [port profiles](README.md) to either side, the smallest section still came out to about 38 m². Our section assignment might have squeezed that area simply by assigning nearby water to other paths. Test a different idea. Let water cross every available wet face within a corridor between D and A. This gives a pressure diagnostic independent of the earlier partition.

![Bed depths and model pressure potential in the 100 m corridor](pressure.png)

## What is connected

Use the previous 326 m entrance path and the same 10 m bed terrain at 0 m NAVD88. Keep connected wet cells out to 40, 100 or 200 m from the nearest path sample. Run with and without the mapped shoreline constraint. The latter is a deliberate relaxation, including terrain below zero that may be isolated behind real barriers. Connect shared faces only. Diagonal contact does not carry water.

Project the cell centers onto the chord from D to A. At each end fix the potential on the connected wet area within 20 m of that terminal plane or beyond it in the outward direction. Only include the component touching the actual terminal cell. Repeat with a 10 m end band at 100 m lateral extent. Fix the potential at D to one and at A to zero. Leave the rest of the boundary closed.

## How current chooses its path

Connect cell centers with two half-cell lengths in series. For each 5 m segment use a 10 m width, the local depth d, the shared Manning roughness n of 0.0338 and the wide-section approximation for hydraulic radius. Add the two resistances K. The signed current through the face depends on the potential difference.

```text
K_half = 5 [n / (10 d^(5/3))]^2
Q = sign(delta) sqrt(|delta| / K)
```

Require the face currents to sum to zero at all interior cells. This minimizes the sum of (2/3) |delta|^(3/2) / sqrt(K) over all edges. Start from the linear network and solve with damped Newton steps. Progressively smooth each absolute head difference as sqrt(delta² + epsilon²), reducing epsilon from 0.01 to 1e-15. Then recompute all flows from the unsmoothed equation. Check the largest interior residual, global imbalance and difference between input work and summed edge dissipation, each divided by inlet flux. Reject values above 1e-6 or heads outside the imposed endpoints beyond numerical roundoff.

Treating both horizontal directions independently amounts to a square-grid drag model. It does not include rotation of the velocity vector, lateral shear, unsteady inertia, tidal changes in depth or bank movement. The unit potential is only a normalization. At fixed depth, rescaling the head difference by a factor scales every discharge by its square root. Reverse the current for negative differences. Use this property to estimate gross exchange in the three open periods under the 268 end-stage gradient from the [port study](README.md), holding A at the parent level. Apply the same gradient without inertia to the rectangular series reference so it has the same pressure budget.

## How much can reach the junction?

The first two numeric discharge columns give m³/s for a 1 m potential difference. The last three columns show gross exchange as a share of the prior simulated 268 exchange, using the actual simulated gradients. The earlier [port results](water.json) include inertia and should not be expected to match these quasi-steady ratios.

| Mask | Lateral limit | Terminal band | Rectangular | Wet faces | Oct 18 | Nov 2 | Nov 19 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mapped | 40 m | 20 m | 79.60 | 89.71 | 10.05% | 10.05% | 9.45% |
| Mapped | 100 m | 20 m | 83.98 | 89.81 | 10.06% | 10.06% | 9.46% |
| Mapped | 200 m | 20 m | 85.67 | 89.81 | 10.06% | 10.06% | 9.46% |
| Mapped | 100 m | 10 m | 83.98 | 89.18 | 9.99% | 9.99% | 9.40% |
| Terrain | 40 m | 20 m | 79.60 | 89.71 | 10.05% | 10.05% | 9.45% |
| Terrain | 100 m | 20 m | 83.98 | 89.81 | 10.06% | 10.06% | 9.46% |
| Terrain | 200 m | 20 m | 85.67 | 89.81 | 10.06% | 10.06% | 9.46% |
| Terrain | 100 m | 10 m | 83.98 | 89.18 | 9.99% | 9.99% | 9.40% |

All eight terrain variants connect. Increasing the lateral limit fivefold changes the estimated flow under one metre of head from 89.71 to 89.81 cubic metres per second. Removing the shoreline adds 13 cells at the largest extent and barely changes the discharge. The separate wet-cell solution permits 9.40 to 10.06% of prior gross exchange. No date or geometry passes the predeclared 80% lower bound. The mapped aperture alone cannot carry the prior flow under this imposed pressure. The result persists after removing the prior section assignment. A wrong route, missing waterway or incorrect short-reach pressure is still possible. Do not enlarge or tune the entrance to fit the simulated flows. Verify the archived connectivity to node 219 and its bed elevations and compare direct pressure and velocity measurements where available.

## Reproduction

Use the same environment and regenerated OUT folder as in the [port comparison](README.md), including its hydraulic stage arrays. Use the checked sections for comparison. The [capacity record](aperture.json) contains the terminal discharges, residuals, potential bounds, stage integrals and period volumes.

```sh
python aperture.py "$INPUT" "$OUT" "$OUT"
python draw_pressure.py "$OUT" "$OUT"
cmp aperture.json "$OUT/aperture.json"
cmp pressure.png "$OUT/pressure.png"
python check_aperture.py
```

The largest normalized imbalance in water or energy is below 7e-10. Analytical straight and variable-depth channels reproduce their imposed solutions. Five checks include a uniform strip and its reversal, unequal depths, diagonal disconnection, a blocked bank and evidence consistency.
