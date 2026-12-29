# Which channel or moving boundary made the biggest current discrepancy?

Can we locate and explain the worst minimum-energy discrepancies instead of counting them only as missed tolerances?

## Design

Use the two previously found maxima for the tide-aware minimum-energy solution. Score no new time, and do not change the geometry, force series or solver. Recompute all 31 unit pressure responses on the real active wet subsets at the peak and the surrounding retained frames. Keep the tide and pressure loading at the indicated times. Repeat a few responses with opposite sign to verify linear superposition.

At each cell split the vector error into the change of the native pressure response with time at fixed linearly blended contact rates and the error in the energy solution for the missing quarter-hour flux. Keep the signed vector contribution for every contact. Check that reconstructed peak magnitudes reproduce the original comparison. Report when the largest contributor differs from the nearest edge.

Recover geographic coordinates from the archived source mesh only after verifying matching triangle, node and depth arrays. Recover the channel number for each contact from the earlier input record and reach order. Report depth, coordinate support, and channel index. No claim of a mapped place name or biological exposure.

## Evidence and decision

Require pulse antisymmetry to 10⁻⁶ m/s and recovered peak agreement within 10⁻⁵ m/s before attributing the error. Retain the two signed correction terms and contribution lengths side by side. Do not interpret the sum of lengths as a net discrepancy.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

These two selected maxima are forensic diagnostics. They cannot establish which locations dominate the whole seasonal error, how large an observed current is or whether other times improve.
