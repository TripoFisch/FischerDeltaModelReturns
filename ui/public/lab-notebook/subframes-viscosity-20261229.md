# Can a shear penalty or the native pressure pattern remove the remaining current peaks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-viscosity-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Penalizing transport gradients cut the worst hourly discrepancy and shifted it to an opening on channel 464. The local guard still failed.

## Question

The minimum-energy current passed four-hour tests and missed hourly peaks. Can we change its physical cost without fitting anything to those peaks?

## Method

Keep all earlier contact, boundary and divergence constraints. Explore three independent alternatives on the original connected grid. Penalize velocity gradients with a local length equal to one cell hydraulic radius (twice area divided by perimeter). Project the actual still-water native unit responses onto the continuous, balanced space. Finally, combine the projection with the gradient penalty. The length is set from geometry for all cells alike. This is a grid-scale smoothing test without calibration of an eddy viscosity.

Use each still-water pressure solution as a piecewise-linear transport target. Multiply the nodal pressure responses by instantaneous still-water depth at the nodes. Check the impulse basis against a native solve. Hold geometry, boundary fluxes, clocks and evaluation support fixed. The synthetic indicator fields are known, while no hidden velocity may inform the correction. Use exact product quadrature on each split triangle for the pressure projection and physical gradients of transport. Check the alternative objectives against zero free parameters.

Retain the previous geometry-only minimum energy as a control. For the recurring maximum discrepancy include its original grid location, nearest mapped contact, distance to the contact and neighbouring cell depths. A numerical feature at a modelled connection does not establish that the same feature exists in nature.

## Measured

Use the previous minimization, current and budget rules at both time spacings. An extreme must remain below the better linear reference plus 0.001 m/s even if the average improves. Count wrong-sign incremental face midpoints separately. Include direct arithmetic failures. Do not transfer a partial pass.

## Results

The still-water impulse basis matched the independent pressure solve within 1.08 × 10⁻¹⁰ m/s. All three variants passed the four-hour current and continuity checks with the prescribed tide.

Combining the pressure projection and gradient penalty gave 0.00197 m/s RMS at hourly spacing and 0.01817 m/s at four-hour spacing. The respective worst discrepancies were 0.10586 and 0.853 m/s.

The hourly peak moved to original triangle 12294 at row 343, 32.5 m from the edge at opening 27. The local threshold was 0.09426 m/s. The added midpoint flow still opposed its required mean in 115 of 15,624 active comparisons.

## Physics

The geometric length in the shear penalty is the triangle inradius. The gradient is a transport gradient. There is no calibrated physical viscosity in this test.

## Prediction

The tide is prescribed. A drop in discrepancy on a known model calculation provides no direct evidence about a real current.

## Decision

Keep the continuous pressure projection and shear penalty for a separate time-interpolation test. Hold operational use.

## Limitations

The nominal pressure pattern derives from the same model as the target currents. It may recover its own numerical choices even when the coastline or forcing is wrong.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the continuous pressure projection and shear penalty for a separate time-interpolation test. Hold operational use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-viscosity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-viscosity-20261229.json)
