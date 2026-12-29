# Can one minimum-energy current replace guesses at every triangle edge?

Can a global streamfunction balance the mapped contact discharges, prevent shoreline jumps and recover the intervening currents more faithfully than local smoothers?

## Design

Use the same connected tide-safe graph and unchanged 31 contact assignments. Start with the calibrated-free geometric graph weights. Keep the prescribed integrated flux of each boundary edge fixed. Permit a single scalar potential increment on each interior vertex so adjacent elements can exchange additional water without introducing any source. Use globally shared nodal transports, zero at nodes touching a solid bank, and one free tangential transport at each edge midpoint. The flow in each triangle is a rotated gradient of the previously tested cubic split with affine transformation.

On the original grid assemble a single sparse quadratic minimization over those freedoms for each unit contact. Start with integrated kinetic energy of the added transport using area divided by still depth. Compare a speed-squared objective with area divided by depth squared, and a shallow-channel penalty with area divided by depth to the five-thirds power. Integrate the squared quadratic transport, with piecewise constant weights, by three-by-three product quadrature on each subtriangle. Compare the functionals to a feasible zero-free-parameter field and check exact boundary flux and local balance in each.

Compare every hidden native velocity and every hourly and four-hour budget using the same timings and original subsets. Keep direct pressure as the reference. Use no withheld current to choose weights or solve gradients. Include both the raw interpolated background and the ideal known synthetic tide.

## Evidence and decision

Require the existing velocity gates for every region and both spacings, boundary and continuity tolerances from the earlier affine test, minimization residual below 10⁻⁷ and no deterioration of the quadratic objective up to relative roundoff of 10⁻⁷. Require no new boundary leakage or loss of a required contact. Keep speed, direction and extreme locations as evidence even if a method does not advance. Do not extrapolate a partial pass to a finer grid.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

Minimizing the depth-weighted increment does not establish the accuracy of the whole flow or its vertical structure. Wet triangles outside the tide-safe graph cannot be evaluated here.
