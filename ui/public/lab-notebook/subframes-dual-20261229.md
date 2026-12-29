# Can the compact 15-minute channel history restore the missing coastal discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-dual-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Sending a missing quarter-hour flow to sea restores the water budget, but the current can still jump sideways between triangles.

## Question

Can a coarse Bay field carry the full channel clock without injecting a net source into its interior?

## Method

Retain the original 15-minute channel forcing as an explicit input. Start from the time-interpolated edge transport with hourly spacing on all three grids, and four-hour spacing as a stress. Establish independent coarse frames by retaining only the matching row indices or regenerating their earlier pressure solution when missing. Reconstruct the 31 signed residuals at every intervening quarter-hour. In this budget test the endpoint transport is the prescribed discharge, so the new correction must carry the actual minus linearly blended boundary values. Keep the previous finite-precision error separate.

Construct a finite-volume graph on wet triangles. Screen for safe depth over the complete idealised tide and pressure envelope without using future water measurements. Exclude edges touching unsupported wet components. Use the prior flow convention, contact ownership and open sea. Prescribe additional inward flow on each safe edge in proportion to length times still depth. Route it over interior and open edges with a minimum-energy potential on the triangle graph. Check total sea discharge, local residuals and total impulse across every contact. A face in a closed component or a dry opening must be reported, never silently rerouted.

Compute a divergence-free constant vector transport per triangle from its three signed fluxes. Test an area-scaled conductance proportional to edge length and water depth divided by centroid separation, a uniform weighting, and a direct opening-only patch. Quantify tangential jumps, required velocities, wet support, storage, width of the basis and time on each mesh. Check the actual total pressure signal separately at withheld times.

## Measured

Require the earlier release budgets at every supported contact, no disconnected or missing channels, no source through any non-channel bank, added sea residual below 10⁻⁶ m³/s, and worst local continuity residual below 10⁻⁶ m³/s. A large tangential jump or an unsupported active opening precludes promotion. This is a linear correction to known transports, distinct from a new pressure solve.

## Results

All 42, 68 and 67 channel edges stayed on the connected safe subset across the original, shoreline and full meshes. The original mesh retained 9,806 of its 13,163 triangles.

The geometry-weighted and uniform graphs passed 11,532 hidden contact checks per grid at hourly spacing and 14,415 at four-hour spacing. Changing the opening alone failed local balance and the ocean discharge test.

Weighting by geometry cut the largest hourly sideways jump on the original grid from 0.706 to 0.194 m/s. With four-hour spacing this grew to 1.797 m/s. The finest grid still had a 0.096 m/s hourly jump.

## Physics

Correcting the signed volume in each element leaves the current parallel to a neighbouring face unconstrained.

## Prediction

The safe subset excludes water that could cross the shallow limit. This calculation preserves a specified section budget without demonstrating trajectory accuracy.

## Decision

Preserve the graph as a balance control. Reject its constant per-triangle current for tracking.

## Limitations

The extra vertical-mean field uses a fixed safe wet graph. It assumes the existing pressure and sea tests are adequate at endpoints. A face budget cannot establish correct interior temperature, wave response or turbulence.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the graph as a balance control. Reject its constant per-triangle current for tracking.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-dual-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-dual-20261229.json)
