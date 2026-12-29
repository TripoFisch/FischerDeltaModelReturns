# Can water turn along a bank without crossing it?

Do the remaining hourly peak errors come from fixing both components of transport to zero where an opening meets a straight bank?

## Design

On the same original graph release one tangent degree of freedom at every node touching exactly one fixed shore edge. At a true corner with multiple bank edges retain zero transport. Keep all normal boundary constraints and all previous shared-edge conditions. Use the prior combined native projection with shear penalty, the same target without the shear term, and the pure gradient alternative. No per-channel tuning.

Use the same four retained-frame time operators, both spacings and the same hidden velocity references. Report changes in the extra flow at the midpoint and endpoints, especially opposite directions and stationary points. Release tolerance, minimization, conservation, continuity and full-domain and near-channel peak and RMS requirements remain unchanged.

## Evidence and decision

Require the same velocity, pressure and numerical checks at both clocks. Verify the newly free nodes have no normal transport across the solid edge. Reject a method as a general velocity solution if release-point direction or the unexamined time and grid still require work. Do not change any earlier study or operational model.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

This is a development test on a known discrepancy. The boundary change concerns only the extra current. The projected instantaneous velocity has no independent measured validation.
