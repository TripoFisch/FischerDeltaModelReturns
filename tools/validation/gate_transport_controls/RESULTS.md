# Known-answer transport controls: results

The current donor-cell transport scheme conserves the tracer but spreads it substantially. The isolated native results agree with the exact discrete donor-cell solution to within 5.57e-13 kg per cell. Physical dispersion, vertical exchange, entrainment and instability-triggered exchange are all zero. This establishes a numerical-spreading diagnosis for these manufactured controls; it is not a measured Golden Gate result, a forecast improvement, or a resolution of the separate coupled hydraulic anomaly.

## Complete declared cohort

All 24 cases completed: three cell lengths (500, 250 and 125 m), two prescribed **advective** Courant values (0.002 and 0.2), and four carriers (constant or reversing, with the two layers moving together or in opposition). Each case carries a smooth positive sinusoid and a central 1,000 m rectangular pulse in separate identical blocks: 48 profile runs, each with 100 kg total and 50 kg per layer.

The geometry is a 4,000 m periodic rectangular ring, 500 m wide, with two 20 m layers. The imposed speed has magnitude at most 0.12 m/s; reversing flow follows a cosine over 44,712 s. The carrier is integrated analytically over each accepted step, with steps split at reversals and snapshot times. Every comparison retains all nine times, from zero through one period at T/8 intervals, and both layers. No time, case, cell or tail was trimmed to improve a score.

These uniform-depth controls differ from the earlier physical top-10 m release. An analytical regression separately checks conservative projection of that original 100 kg slab onto 1/2/4/8 layers: one and two layers smear its initial vertical support by construction, while four and eight layers represent the 10 m slab boundaries. The present counterflow controls do not claim otherwise.

## Accounting and exact-answer checks

The independent NumPy scorer passed **2,038,904 checks** over the complete matrix. Its protocol and source were frozen before the returned outcomes were inspected. Fourteen analytic/adversarial scorer tests pass; retained native receipts report 17 Rust tests and strict Clippy checks passing. Three representative coupled replays preserve all NPZ files, including checkpoints, bitwise; 7,424,032 scientific array bytes were compared. The shared-kernel extraction supplies a test interface to the existing scalar update, without an advection improvement in this baseline.

| Check | Largest retained discrepancy |
| --- | ---: |
| Cell water inventory | 0 m3 |
| Cell salt-content inventory | 1.94e-6 PSU m3 |
| Per-layer dye total | 1.98e-12 kg |
| Raw dye versus exact discrete recurrence | 5.57e-13 kg/cell |
| Accepted versus requested discharge | 0 m3/s |
| Prescribed average velocity RMS error | 9.48e-14 m/s |
| Integrated carrier displacement error | 9.16e-10 m |

All recorded carrier flows are spatially uniform, with no water-cap activation and no dispersion exchange. Full per-face histories are not independently reconstructed: uniformity and cap diagnostics are certified by the native exporter at each step. Raw snapshot inventories, clocks, initialization, analytic carrier integrals and discrete transport are checked independently.

The inventory tolerance is `1e-7 + 1e-10 * max(abs(expected), abs(observed))` in the relevant inventory units. Exact discrete agreement and accounting are acceptance checks; no continuum-accuracy pass threshold was invented after seeing these results. Positive, conserved inventories alone do not establish an accurate plume.

## Spreading after reversal

After one reversing period the exact advective pulse returns to its initial support. At 125 m and advective Courant 0.002, **48.31%** of the simulated mass lies outside that 1,000 m support, and **29.26%** lies outside the support enlarged by 250 m at each end. This is redistributed mass, not lost mass. The circular centroid returns essentially exactly, demonstrating why checking only centroid and conservation would miss the shape error.

The table retains every grid and timestep variant for the reversing, same-direction carrier. Fractions are identical in its two layers. The last two columns are RMS values of relative L1 mass error over the eight noninitial common times; they are dimensionless errors against exact periodic cell averages, not fractions of mass lost.

| Cell length (m) | Advective Courant | Final pulse outside support | Final pulse outside support + 250 m | Smooth common-time L1 error | Pulse common-time L1 error |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 0.002 | 69.19% | 55.51% | 0.206165 | 1.012560 |
| 250 | 0.002 | 60.08% | 43.24% | 0.141921 | 0.836070 |
| 125 | 0.002 | 48.31% | 29.26% | 0.086055 | 0.719654 |
| 500 | 0.2 | 67.64% | 53.64% | 0.193669 | 0.973910 |
| 250 | 0.2 | 57.48% | 39.99% | 0.127449 | 0.784134 |
| 125 | 0.2 | 45.35% | 26.01% | 0.075031 | 0.668074 |

At this full-period endpoint the exact pulse aligns with the grid, so the projection-only outside-support floor is zero apart from roundoff. At other times, averaging a sharp edge into a finite cell produces its own apparent tail; the full scores report that projection floor separately instead of calling all outside-support mass transport error.

Periodicity matters. At 125 m / 0.002, 3.46% of the pulse is within 500 m on each side of the moving coordinate chart's seam (1,000 m total) at the endpoint. Its chart variance is 501,077 m2, versus 83,333 m2 for the exact projected pulse. These are explicitly periodic-chart statistics. The scorer also reports circular statistics and the exact discrete reference; it does not treat wrapped moments as unbounded plume variance.

## Refinement and timestep interpretation

All **32 spatial comparison groups** have decreasing common-time RMS L1 error across 500, 250 and 125 m. Those groups retain all four carriers, both Courant values, both profiles and both layers. Successive log2 error ratios range from 0.126 to 0.764. These finite-grid results show improvement but do not demonstrate an asymptotic accuracy order or sufficient transport resolution.

All **48 fixed-grid timestep comparisons** have larger continuum error at the smaller advective Courant 0.002 than at 0.2. For the inactive-limit donor-cell scheme, a step with `nu = abs(u)*dt/dx` adds unbounded random-walk variance `nu*(1-nu)*dx^2`. Reducing the timestep at fixed grid therefore can increase artificial spreading. The exact periodic discrete recurrence, rather than an unbounded approximation, is the hard check used here.

The two timestep levels establish sensitivity only, not temporal order. Their prescribed **advective** Courant values are not the full solver's external-wave Courant limits. This result is not permission to increase the hydraulic timestep. Likewise, opposing-layer controls are scored layer by layer: cancellation of net section flow, or broadening from differing layer displacements, is not evidence of physical mixing.

## Separate hydraulic diagnostic

A retained, post hoc analysis of the earlier coupled 125 m cases keeps the hydraulic anomaly separate. The 30 s / wave-Courant 0.7 run reaches 0.31603 m/s at the final 89,424 s endpoint, after its shortened 24 s interval. Its maximum on the shared regular 60 s grid is 0.14358 m/s; the other retained refinements are approximately 0.11902–0.11908 m/s on that same regular support. Both supports are reported, so the final shortened interval is neither hidden nor confused with a regular-grid maximum.

Those endpoint diagnostics do not reconstruct native substep phase, internal-wave dynamics, or momentum/energy budgets. They do not establish a particular cause. The prescribed-carrier experiment bypasses momentum and cannot explain or repair this hydraulic response. The original anomalous result remains retained.

## Decision

Use this baseline to test a separately declared advection improvement. Preserve positivity, constant concentration, scalar passivity, native-kernel parity and all inventory checks; compare every continuum-error group and disclose harms. Do not fit physical dispersion to remove numerical spreading. If physical dispersion is tested later, the native parameter is a length `ell`, with uniform-carrier analogue `K(t) = ell*abs(u(t))`; diffusion accumulates through reversal rather than reversing with the flow.

The full `scores.json` retains every case, time, profile, layer, tail, circular/chart moment, carrier error and refinement comparison. The independent `result-summary.json` extracts the numbers used here with source hashes. No measured current score or operational spill forecast changed in this experiment.
