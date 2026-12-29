# Can the compact 15-minute channel history restore the missing coastal discharge?

Can a coarse Bay field carry the full channel clock without injecting a net source into its interior?

## Design

Retain the original 15-minute channel forcing as an explicit input. Start from the time-interpolated edge transport with hourly spacing on all three grids, and four-hour spacing as a stress. Establish independent coarse frames by retaining only the matching row indices or regenerating their earlier pressure solution when missing. Reconstruct the 31 signed residuals at every intervening quarter-hour. In this budget test the endpoint transport is the prescribed discharge, so the new correction must carry the actual minus linearly blended boundary values. Keep the previous finite-precision error separate.

Construct a finite-volume graph on wet triangles. Screen for safe depth over the complete idealised tide and pressure envelope without using future water measurements. Exclude edges touching unsupported wet components. Use the prior flow convention, contact ownership and open sea. Prescribe additional inward flow on each safe edge in proportion to length times still depth. Route it over interior and open edges with a minimum-energy potential on the triangle graph. Check total sea discharge, local residuals and total impulse across every contact. A face in a closed component or a dry opening must be reported, never silently rerouted.

Compute a divergence-free constant vector transport per triangle from its three signed fluxes. Test an area-scaled conductance proportional to edge length and water depth divided by centroid separation, a uniform weighting, and a direct opening-only patch. Quantify tangential jumps, required velocities, wet support, storage, width of the basis and time on each mesh. Check the actual total pressure signal separately at withheld times.

## Evidence and decision

Require the earlier release budgets at every supported contact, no disconnected or missing channels, no source through any non-channel bank, added sea residual below 10⁻⁶ m³/s, and worst local continuity residual below 10⁻⁶ m³/s. A large tangential jump or an unsupported active opening precludes promotion. This is a linear correction to known transports, distinct from a new pressure solve.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

The extra vertical-mean field uses a fixed safe wet graph. It assumes the existing pressure and sea tests are adequate at endpoints. A face budget cannot establish correct interior temperature, wave response or turbulence.
