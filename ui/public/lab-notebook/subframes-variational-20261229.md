# Can one minimum-energy current replace guesses at every triangle edge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-variational-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

A single energy minimization passed the four-hour current and water-budget checks with the known tide. Hourly peaks were still too large.

## Question

Can a global streamfunction balance the mapped contact discharges, prevent shoreline jumps and recover the intervening currents more faithfully than local smoothers?

## Method

Use the same connected tide-safe graph and unchanged 31 contact assignments. Start with the calibrated-free geometric graph weights. Keep the prescribed integrated flux of each boundary edge fixed. Permit a single scalar potential increment on each interior vertex so adjacent elements can exchange additional water without introducing any source. Use globally shared nodal transports, zero at nodes touching a solid bank, and one free tangential transport at each edge midpoint. The flow in each triangle is a rotated gradient of the previously tested cubic split with affine transformation.

On the original grid assemble a single sparse quadratic minimization over those freedoms for each unit contact. Start with integrated kinetic energy of the added transport using area divided by still depth. Compare a speed-squared objective with area divided by depth squared, and a shallow-channel penalty with area divided by depth to the five-thirds power. Integrate the squared quadratic transport, with piecewise constant weights, by three-by-three product quadrature on each subtriangle. Compare the functionals to a feasible zero-free-parameter field and check exact boundary flux and local balance in each.

Compare every hidden native velocity and every hourly and four-hour budget using the same timings and original subsets. Keep direct pressure as the reference. Use no withheld current to choose weights or solve gradients. Include both the raw interpolated background and the ideal known synthetic tide.

## Measured

Require the existing velocity gates for every region and both spacings, boundary and continuity tolerances from the earlier affine test, minimization residual below 10⁻⁷ and no deterioration of the quadratic objective up to relative roundoff of 10⁻⁷. Require no new boundary leakage or loss of a required contact. Keep speed, direction and extreme locations as evidence even if a method does not advance. Do not extrapolate a partial pass to a finer grid.

## Results

The three costs each used 27,486 free controls on the original 9,806 connected triangles. Every minimization improved its objective and passed the numerical flux constraints.

With the known tide the four-hour kinetic energy solution reduced RMS from 0.15639 to 0.01907 m/s and the maximum from 1.180 to 1.074 m/s. Prescribing the tide alone gave 0.04210 m/s RMS and a smaller 0.573 m/s peak without the required flow correction.

The hourly kinetic energy solution lowered RMS from 0.01226 to 0.00203 m/s. Its 0.129 m/s peak exceeded the 0.099 m/s reference. Squaring depth or using its five-thirds power raised the peak to 0.201 and 0.178 m/s respectively.

## Physics

Shared derivative and exchange freedoms can recover a continuous and conservative four-hour signal under known forcing. A severe local mismatch remains when the baseline is already close.

## Prediction

The benchmark is the original pressure solution. No independent tide or current measurements were used to fit or validate the alternative.

## Decision

Keep the balanced energy solution as an experimental reference. It missed the hourly peak rule, so there was no transfer to the larger grids.

## Limitations

Minimizing the depth-weighted increment does not establish the accuracy of the whole flow or its vertical structure. Wet triangles outside the tide-safe graph cannot be evaluated here.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the balanced energy solution as an experimental reference. It missed the hourly peak rule, so there was no transfer to the larger grids.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-variational-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-variational-20261229.json)
