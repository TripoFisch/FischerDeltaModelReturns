# Can a shear penalty or the native pressure pattern remove the remaining current peaks?

The minimum-energy current passed four-hour tests and missed hourly peaks. Can we change its physical cost without fitting anything to those peaks?

## Design

Keep all earlier contact, boundary and divergence constraints. Explore three independent alternatives on the original connected grid. Penalize velocity gradients with a local length equal to one cell hydraulic radius (twice area divided by perimeter). Project the actual still-water native unit responses onto the continuous, balanced space. Finally, combine the projection with the gradient penalty. The length is set from geometry for all cells alike. This is a grid-scale smoothing test without calibration of an eddy viscosity.

Use each still-water pressure solution as a piecewise-linear transport target. Multiply the nodal pressure responses by instantaneous still-water depth at the nodes. Check the impulse basis against a native solve. Hold geometry, boundary fluxes, clocks and evaluation support fixed. The synthetic indicator fields are known, while no hidden velocity may inform the correction. Use exact product quadrature on each split triangle for the pressure projection and physical gradients of transport. Check the alternative objectives against zero free parameters.

Retain the previous geometry-only minimum energy as a control. For the recurring maximum discrepancy include its original grid location, nearest mapped contact, distance to the contact and neighbouring cell depths. A numerical feature at a modelled connection does not establish that the same feature exists in nature.

## Evidence and decision

Use the previous minimization, current and budget rules at both time spacings. An extreme must remain below the better linear reference plus 0.001 m/s even if the average improves. Count wrong-sign incremental face midpoints separately. Include direct arithmetic failures. Do not transfer a partial pass.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

The nominal pressure pattern derives from the same model as the target currents. It may recover its own numerical choices even when the coastline or forcing is wrong.
