# Can a lateral velocity calculation conserve momentum and dissipate energy?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-balance-20261229.html) · Cross-section flow · 2026-12-29 · completed

Velocity shear conserved the sectional force balance and dissipated energy in all tested cases.

## Question

Could resolved shear across the section replace the preceding fitted interaction constant, especially where a rough shelf touches a faster deep core?

## Method

Use a finite volume balance of gravitational driving, wall drag and lateral stress at common stage. Test the velocity-gradient formulation inspired by Wark equation 4.3 with fixed nondimensional lateral eddy viscosity 0.16 and stress depth based on the shared wet face. Compare zero lateral transfer, 0.04 and 0.64. Enforce equal and opposite interior stress. Check mirrored and uniform sections, isolated pools, positive flow, residual and nonnegative dissipation. Include stress at a submerged vertical step separately from the bed beneath the deeper cell.

## Measured

Require a maximum integrated normalized momentum imbalance below one in a million, no speed reversal with positive slope, no cross-dry flux and no net creation of energy by velocity-gradient shear. Retain solver failures.

## Results

At the registered 0.16 coefficient, the largest normalized residual across tested grids was below one part per billion in both the 304 development cases and 127 measured field pairs. No laboratory or field solution produced negative net shear dissipation.

The hydraulic controls reproduced all 18 earlier laboratory-section flow calculations. Synthetic tests checked an isolated valley, uniform water depth, positive flow, reflection and a shifted elevation datum.

## Physics

Equal and opposite shear forces preserve momentum. With a velocity gradient they also oppose relative motion across each wet interface.

## Prediction

Passing this test did not solve the laboratory mesh sensitivity or establish a gain in the British field comparisons.

## Decision

Retain the velocity formulation as a research reference. Keep its promotion blocked by the resolution and transfer tests.

## Limitations

Retrospective field and laboratory hydraulics from Wark's 1993 public Glasgow thesis. Only source metadata and a few example measurement fragments were inspected before registration. The earlier Wallingford, Myers and Newcastle laboratory trials are development evidence. Their published measurements are reused openly as such. British field rating curves are a separate cross-site transfer test without chronological claims. The author's roughness choices and stage-discharge values can be dependent. No 2025 or protected Bay periods, production edits or new observations of live rivers.

Isolated hydraulic research with measured boundary data. No forecast skill or production change follows.

## Reproduction

Use an isolated workspace and restore the separately archived published thesis and source receipt. Follow the offline instructions, then run python -B verify_lateral.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lateral-rivers-balance-20261229.json)
