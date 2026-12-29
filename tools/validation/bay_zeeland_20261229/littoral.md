# A conservative two-dimensional time-domain challenge

Supplement to [the surface experiment](zeeland-surface-plan.md), [the wetting experiment](zeeland-wet-plan.md) and the [selection rules](routes.md). The registered geometry, pressure and harmonic results are known. The independent field windows remain unread.

## Geometry and mean state

* The linear plane retains the mean-level cells and all faces in the [harmonic calculation](wave-design.md). Compare its implied volume change against physical storage. Quantify cumulative missing volume at low water and newly wetted area left out of the domain at high water. Keep it as a mechanism control, never the validation choice.
* The moving-water calculation retains only the connected parts of the 20 m survey deeper than 3 m as momentum paths. Inspect the 4 m sensitivity separately. Use the same block and face integration as before with the shallower connections removed. No permanently submerged mobile area may actually dry. Preserve the number, area and coordinates of contributing sensors. A gauge falling outside the active core reads its assigned storage level, and the spatial offset is reported.
* For both cutoffs, give each omitted pixel one hydraulic owner on the deep graph via four-way least-cost water paths as in the [route assignment](routes.md), using the entire interior set below +3 m. Preserve mean-level area and volume of 313.7944 km² and 2,769,778,168 m³. At 0.10 m levels from −3 to +3 m integrate the depth of every contributing 20 m column with drying. Use linear interpolation between those totals and vertical walls above +3 m. Solve that storage law by iteration. Report unresolved upper excursions and invert pressure on the computed surface. Horizontal momentum area remains that at mean level. At this stage no wind stress, weather pressure, Coriolis term or velocity advection is introduced.
* For every mesh compute the effective-aperture vector-drag M2 solution with 1.4 m amplitude on that specific graph and its reference wet area. Keep its internally computed face drag, without fitting any observations, for all time-domain tests. No individual velocity or pressure is prescribed from an interior gauge.

## Conservation and gate physics

Use D for the cell-by-face incidence matrix with the positive end at the cell of origin. Let P distribute a vector of incoming gate discharges G onto the three entrance lines. For every time step solve

```text
V(z1) − V(z0) + Δt D Qθ − Δt P Gθ = 0
Q1 − Q0 = Δt [(g A / Δx) Dᵀ zθ − r Qθ]
```

Subscripts 0 and 1 mark the two ends of a step. The θ value combines these with weights 1 − θ and θ. Use the same θ = 0.6 as the native model. Compute a sparse factorization of the positive storage-plus-face operator once per resolution and time step. Eliminate the gate boundary by a small dense response matrix. Solve the actual signed head law through its inverse at each port so a zero flow is well conditioned. Freeze the vector resistance r and mean section A over the hydrograph. The linear reference is solved directly. For the shoreline case include the nonlinear volume difference explicitly in the iteration and converge to the stated volume tolerance.

Apply total effective aperture below reference level of 1,800 × 7.5 × 0.82 m² for the existing barrier, 17,600 × 0.82 m² for the revised geometry, and 17,550 m² once for [the historical effective case](zeeland-effective-plan.md). Share these among the three passages as in the harmonic test. For the old opening distribute its total width by the same area fractions. For the other two use measured span counts for each arm and the common overhead limit of +1 m. Divide an arm's area and width among its segments by intersected length. Multiply the clear opening area on the higher side by the respective coefficient. Keep all three formulations and do not infer exact individual sill heights. Obtain the ramped exterior, stage initialization and operator closure rule directly from the previous model. For the pressure at reopening use the area-weighted mean inside all ports from the prior step. Force the exterior alone. Confirm that Veerse Meer starts exactly on a constant sluice target and has no imposed inflow or fault. If there is a target change or forced exchange, withhold a standalone solution.

## Tests

1. Check a two-cell standing wave, lake at rest, reverse head and spatial budget residuals. Validate inverse gate direction against the explicit submerged formula at the computed port levels. Never infer pressure accuracy from a stage score.
2. Report storage, gate power, through-flow, sealed-state leakage, minimum wet head, submerged-area failures and iteration counts. Bound absolute net volume error including start by 0.001 prism and require finite solutions. Require open pressure residual below 10⁻⁸ m and summed absolute local volume residual below 1 m³ per step. Stop at failed convergence. Withhold an active wet case that runs dry or omits a flowing connection.
3. Use the registered 300 s and 150 s checks at 200 m. Repeat the most promising eligible surface treatment at 100 m, both clocks. Evaluate 4 m core changes as a separate representation sensitivity on the 200 m grid. The primary comparison keeps original and revised opening controls, continuous ordinary development, the original incomplete calendar, and Storm Pia. Compare every station at the original times. Apply the mesh and station rules before considering the one independent field test.
4. Recheck that individual passage currents dissipate energy and identify any timing offset at closure and reopening. The nonlinear pressure law is instantaneous in this model. Real closures and gates have finite actuation times. A correct response to the modeled decision alone does not prove actual operation.
