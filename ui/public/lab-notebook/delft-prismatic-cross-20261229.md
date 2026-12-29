# Does a correction learned on the Scheldt dock transfer back to the straight tank?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-cross-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The dock-inspired limits make the near limit of the Delft salt front more accurate but move its farthest reach in the wrong direction.

## Question

The two experiments disagree on the value of sustained shear at a boundary.

## Method

Move both the critical mouth control and inertial head correction to the 35 Delft settings without changing either coefficient. Retain all matched failures. Measure high and low reach lengths, tidal excursions, timing, settling and conservation against the original grid at 500 and 250 m. Use the published detection limit and full ocean boundary. A sharp discontinuity or salinity step in the mouth cell must converge before any claim of transfer.

## Measured

Require water and salt closure, nonnegative concentrations and timestep stability. Any change must improve multiple independent measures and hold up at finer resolution before recommendation. No coefficient fit on these tests. Preserve failed cases.

## Results

All 35 physical settings settle with the two cell sizes and five alternatives. Three lack a measured minimum. On 250 m cells the baseline eight-layer mean absolute errors are 1.94 km for maximum penetration, 3.60 km for minimum and 2.77 km for total travel.

Limiting the opposing speed gives corresponding errors of 2.29, 3.04 and 2.66 km. Imposing the additional bulk-speed constraint gives 3.81, 2.85 and 2.50. Charging a single velocity head gives 2.73, 2.90 and 2.60. Transporting horizontal shear gives 2.79, 2.86 and 2.58.

On 500 m cells the weaker anomaly limit reduces mean midpoint error from 2.57 to 2.31 km. The midpoint error stays close to 2.31 km at 250 m, while maximum reach deteriorates. The throughflow test does not justify a universal condition at the entrance.

## Physics

A side entrance limits a returning jet. An estuary mouth also exchanges water with a large moving reservoir. A local bound can limit both processes indiscriminately.

## Prediction

Each addition has at least one measured cost. Even the direction of improvement depends on the chosen tide phase.

## Decision

Keep hydraulic controls distinct for an open estuary and a dead end. Do not propagate a change simply because one lab improved.

## Limitations

Repeated research cases. Tabulated physical flume data are reported at prototype scale. An open sea face and the actual mixed water just outside the tank may supply different salt concentrations.

Development experiment motivated by known laboratory failures. Table 7.4 bottom volume is inferred, point measurements cannot determine cross-section transport. Do not apply the dock scale or the distortion factors to Bay forecasts.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-cross-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-cross-20261229.json)
