# Does an oscillating viscous layer recover the island’s observed velocity split and reversal order?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-stokes-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Resolving vertical diffusion in the physical flume recovered thousands of missed opposing samples and improved timing. It also raised too many false alarms.

## Question

The recorded period, bed and depth let us test a vertical diffusion alternative to bulk drag. Does either law reproduce observed upper and lower velocities around the island?

## Method

Use Run24 by Branson at UWA. At each column use only the first half to fit the fundamental of the observed sampled mean. Multiply the fitted oscillation by the analytic constant-viscosity response to a uniform oscillating pressure gradient with a stationary bed and a zero-stress surface. Normalize over the sampled heights, preserving the measured column mean. Compare neutral quadratic drag, no shear, the fundamental response and a causal multi-level vertical diffusion calculation constrained to the instantaneous measured mean with the same boundary conditions. Use the water viscosity implied by the recorded Reynolds number, diameter and reference speed. Do not fit a mixing coefficient.

## Measured

Use all complete 12-level columns in fluid outside the cylinder. Compare radii from 0.5 to 1.5 diameters and beyond, again excluding weak image weights under 0.9. Use the recorded U0 as the scale. Test 2%, 5% and 10% thresholds. Compare second-half errors, signs and turn offsets by position. Check pressure response, closed mean and numerical convergence with a finer vertical grid. Require improvement over drag and no-shear, preserving hits and reducing false calls in both zones. Treat each cycle as repeated forcing, not an independent field record.

## Results

Near the island, error in the split fell from 0.989 mm/s with ordinary drag to 0.761 for the periodic calculation and 0.713 for time-dependent diffusion. Farther away the corresponding errors were 0.779, 0.482 and 0.450 mm/s.

At the 5% threshold, time-dependent diffusion detected 3,011 of 5,363 signed near-zone samples and 6,817 of 7,824 farther away. It made 3,618 and 6,958 false calls. The periodic calculation gave 2,667 and 6,495 hits, with 4,943 and 10,515 false calls.

Penalized near-zone timing improved from 1.96 to 1.40 seconds in the negative direction and 1.42 to 0.76 in the positive direction. Far-zone scores changed from 1.09 to 0.74 and 1.44 to 0.39 seconds. These timings use interpolated two-second frames.

Doubling the grid and substeps changed the half-difference by 0.0050 mm/s RMS. The imposed mean was preserved within 3.5e−18 m/s.

## Physics

A no-slip bed and stress-free surface explain part of the delay between the layers. More accurate mean layer motion still leaves many incorrect signs.

## Prediction

This physical test uses measured column speeds. It does not establish that molecular viscosity is an adequate field closure.

## Decision

Keep the diffusion test. Reject a direct field substitution and test additional mixing under the same forcing.

## Limitations

All comparisons use one physical run and a shared, time-varying driver. The temporal grid is coarser than several interpolated timing differences.

This is a neutral island flow on a 2.3 cm water depth. A laboratory result alone does not transfer to the real river. Only Run24, ensemble identifier G0_dt2.0_de0.5_ne5, is used. Earlier metadata and first-half axis scales were examined. Later velocities were not inspected before this registration. No direct salinity observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-stokes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-transfer-stokes-20261229.json)
