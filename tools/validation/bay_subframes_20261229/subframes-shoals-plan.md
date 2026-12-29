# Can we afford the actual pressure calculation where the tide exposes mud?

Can retaining every quarter-hour water level and discharge give the forward pressure solution faster, including the shallow steps the earlier acceleration returned to a direct solve?

## Design

Use the exact pressure equations of each retained and hidden quarter hour on the original grid. Compare full direct pressure, the earlier wet-only iteration, a restriction of the still-water inverse to the true set of wet connected unknowns, and two alternatives that solve for the heavily affected shoreline separately. Recompute the current wet areas, connected components, free and fixed nodes and sea reactions on every shallow step. No dry or isolated cell gets an unknown. Use the established wet-only iteration for all fully wet steps at least 0.10 m deep.

First compare three methods against the direct solve on all shallow steps. For the local corrections use a direct inverse of the patch of nodes with instantaneous depth below half the still-water depth or vertices of partly dry elements. Compare addition to a symmetric composition that projects out this patch before the restricted solve and again after. Keep every non-convergence and direct fallback visible. Stop iteration at 60 steps and return to the direct solve if the relative linear residual exceeds 10⁻⁷ or convergence fails.

Choose the fastest passing shallow treatment by median wall time over three alternating runs including initialization. Test on every original-grid frame against both direct and the earlier wet-only iteration in three rotating runs. Check a shoreline and a full-grid sample using the existing retained rows only if the repeated original-grid result qualifies. Time complete crossing calculations, including all safety fallbacks, separately from the rest of the forecast. Check failed dry forcing explicitly.

## Evidence and decision

Require unchanged unsupported-case rejection, all release tolerances, no additional strict section failures in either precision, maximum speed discrepancy within 10⁻⁶ m/s and relative linear residual at most 10⁻⁷ for the iterative solutions. Include unprocessed shallow controls. Require lower median seconds than direct and earlier wet-only mode, at least 5% better than the latter on the original grid with two of three paired runs faster, and no mesh transfer regression. Preserve adverse cases. This is a research-only optimisation.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

These are direct numerical replication and timing tests. Passing them would improve feasible temporal resolution, without showing the physical accuracy of the pressure equations in tidal mud. Shared compute timing is uncertain.
