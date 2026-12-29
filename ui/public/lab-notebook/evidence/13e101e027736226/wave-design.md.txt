# Wave calculation fixed before running

This supplements the [registered harmonic test](zeeland-wave-plan.md). The four stations and measured harmonics are identical to the [diagnostic](propagation.json). Only the connected negative part of the 2019 survey is wet. Extend the last computational row north with dry cells as needed. Use square 100 m and 200 m coarsenings on the 30,000 E, 375,000 N RD New origin. Count every contributing 20 m square for surface area. At each shared face sum 20 times the lesser water depth on each adjacent wet pair. Gaps stay dry. Retain fractional face lengths in hydraulic depth. Treat the partial cells as single mixed volumes, allowing unresolved shortcuts where an island spur or thin dike falls within a block. Report the integrated wet area and connected graph count.

## Boundary

Represent the three openings by short transversal cell lines within the surveyed interior entrances. Table values in metres are from inspection of the 2019 water and bed surface at the west cut. They are approximate sections inward of the works, not surveyed pier locations.

| Arm | RD New easting | Centre northing | Projected width for selection |
|---|---:|---:|---:|
| Roompot | 37,400 | 403,500 | 1,220 |
| Schaar | 39,400 | 407,430 | 640 |
| Hammen | 39,800 | 409,170 | 600 |

For each transect use the block at the easting, counting all connected native wet pixels intersected by the northing range. Distribute that arm's net opening proportional to intersected wet length. Allocate the 17,600 m² by gross opening share from the [prior physical study](../bay_dutch_20261229/geometry.py). Use a prescribed interior surface on all transect cells to isolate routing. Separately, connect every transect cell to a common offshore elevation using its own quadratic resistance and the original 0.82 coefficient. This leaves surge control, Veerse exchange, pressure gradients outside the sluices and wave setup out. Drive both at 1.4 m harmonic amplitude, with harmonic period 12.4206 hours. Sample the three real station blocks, no searches for an alternative waterway.

## Physics

Take the real part of phasors times exp(i ω t). A surface difference drives face flow with admittance g A / [Δx (i ω + r)]. Use g = 9.81 m/s². The linear friction rate r = 8 / (3 π) g n² U / h^(4/3) approximates the fundamental of quadratic Manning resistance. Preserve n = 0.026 s/m^(1/3). A wet cross section A uses the depth sum above, h is A divided by its wetted width. For gates, admittance = 2 g C² A / [(8 / 3 π) U]. For constant drag use U = 1 m/s internally. Use ω times 1.4 m times the wet area divided by the full opening area at gates, the speed required by storage for a standing 1.4 m tide. These speeds are linearization references, not measurements.

Also solve the nonlinear amplitude iteration with (a) individual face speed and (b) orthogonal reconstruction. For (b) include the average of perpendicular-component velocity phasors estimated on the two incident cells from the opposing interface areas. Use the square root of summed squared moduli as a proxy for peak speed, exact when components align in time. Both use the absolute modeled gate velocity at every link. Under-relax speed toward the new estimate by 0.55, floor at 0.001 m/s to avoid infinite gate admittance at rest. Stop at relative Euclidean speed update below 10⁻⁵ for both gate and internal fields or after 70 solves. Report failures. The vector proxy omits rotational timing of bottom stress. No Coriolis, advection, wetting or harmonics in the calculation.

## Checks

Require a single connected graph, exact surface accounting, passive work, complex mass imbalance and energy defect below 10⁻⁶ of input current and mean power. Require both meshes to agree within five minutes and 5% relative gain at every measured point for the same boundary. Compare interior ratios relative to Roompot inside as well as the exterior ratios of the pressure cases. Use the complex RMS of harmonic discrepancy. The prescribed entrance head is only eligible for interior ratios. Fixed and both iterated cases remain visible with the same tests. Treat improvements in this one harmonic as mechanism evidence only. The [full time-domain decision](zeeland-fresh-plan.md) is independent.
