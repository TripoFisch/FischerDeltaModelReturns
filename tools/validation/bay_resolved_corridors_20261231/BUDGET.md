# Can the original and retained cells share a bounded local water balance?

The circulation test left one deep San Pablo triangle contributing about 69% of the incremental squared discrepancy after enforcing direction limits. Its numerical cause needs a grid-independent explanation. The preceding test kept the water balance of every small half-sector individually. The pressure data actually constrain a full vertex, and do not uniquely identify how its water divides among sectors.

## Diagnostic

Keep the existing 27 states and all whole-footprint, channel, shallow and geographic checks. Locate the original contributions to the high-residual coarse cells, distinguishing a distortion of one small contact from widespread sign errors or temporal mismatch. Attribute increments with a linear decomposition of the exact clipped-face operator. Evaluate the outside bank and the direct velocity control independently. No use of a subsequent water level to construct any flux. No masked exclusion of the largest residual.

## Independent balances

For shared primal half-faces touching a vertex with an unsafe trace, let d be a change to one outgoing transport. Its neighbor receives the negative. The two sectors inherit equal and opposite divergence increments. Their common source vertex budget remains fixed. The sum of both small triangle increments in a sector is its divergence increment, and an equal split fixes the diagonal. Keep the medians, other vertices, all external fluxes and all original half-face limits. Include an explicit limit on every diagonal change equal to 0.10 m/s plus ten percent of its initial speed, with no reversal of active currents.

Construct the sparse operator mapping those changes to the exact integrated shared flux on each retained edge and thence to the clipped retained-cell area budget. Independently verify predictions with the original integrator. Test strict compatibility with retained edges, or with their net divergence. Record infeasibility. For a constrained best effort, relax only the unattainable diagonal limits by the smallest direct fallback envelope already used by the benchmark limiter. Retain the original half-face admissibility interval without exceptions. Keep any remaining failures visible.

A. Minimize the area-weighted change in water divergence on the original sectors. This local alternative uses only the original mesh.

B. Minimize the change in divergence on intersected retained cells. Keep all retained-face transport inside the active sign and speed guard whenever the original bounded control is admissible. Where it is already outside the envelope, require no further excursion. Keep the underlying divergence scale honest by reporting changes on the original sectors as well. Use a small dimensionless regularizer to break ties, applied to squared change divided by local face area. Do not optimize against subsequent mass, speed or station outcomes.

C. Try a physically distinct allowance if the first two leave a significant imbalance. Instead of fixing equal halves, assign different changes to the two subvolumes of a sector, keeping its net fixed. Test a change to the shared diagonal within the original speed limits, with a budget cost penalizing large intra-sector redistribution. This has no direct source observation. Report the budget variation and whether the retained-water benefit comes from concentrating it at small scales.

Require all source vertex budgets and every integrated flux identity to hold below 1e-6 m³/s. Compare with both the earlier bounded and the unbounded controls. Record coarse sign failures against the source, the half-face limits, diagonal excess, local sector changes, RMS water consistency in every geographic group and bank preservation. A result benefiting only the offending cell, requiring offline observations, inducing new opposing coarse directions or generating excessive subvolume distortions does not justify live use. Keep independent of the vertical compression study and archive every failure.
