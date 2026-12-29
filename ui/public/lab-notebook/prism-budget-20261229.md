# Does the two-dimensional tide conserve exchanged water and wave power?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-budget-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

All 1,456 harmonic calculations met the water and energy tolerances. This does not establish the correct volume of tidal exchange.

## Question

Can connected patches fill and empty with a shared water budget across the peninsula, narrows and inland passage?

## Method

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

For the rotating variant use a constant Coriolis factor at 38°N. Couple transverse discharges with a skew-symmetric matrix built from normalized velocities on adjacent faces. Its real contribution to net cycle-mean power must vanish. Compare no rotation and reversed rotation at the same frequencies and geometry, without changing friction. This is a rotating two-dimensional transport experiment. The compact state stores full volume and phase on separate connected water patches, without vertical salinity or direct validation of shear.

Test a straight prismatic tank with an analytical reflecting solution, an outgoing channel, one-dimensional reduction and rotation symmetry. Inspect the full 600 m model across all 56 astronomical modes. Where the model has a clear ocean boundary at the Golden Gate, report the M2 tidal prism and the net residual over a complete cycle. State the cross-section and forcing amplitude. Compare its scale to the published USGS order-of-magnitude estimate for tidal exchange without fitting to that estimate.

## Measured

Reject an affected run before predictive evaluation if normalized continuity, energy balance or momentum residuals exceed 1e-7 or an eigenmode has no stable gate response. Require positive friction loss, no incoming energy at a passive eastern cut and zero net exported volume for a complete harmonic cycle. Report numerical limits and the maximum residuals for every candidate. Any meter projection must remain outside the water budget.

## Results

Thirteen cases times 56 frequencies times two training years passed the 10⁻⁷ relative residual requirement. The worst recorded ratio was 4.50 × 10⁻⁸ or smaller. Tests also checked a closed analytical tank, traveling wave and reversed rotation.

The 2022 San Francisco M2 fit had 0.581 m amplitude. Peak oscillating Golden Gate discharge was 110,798 m³/s in the primary case. Its one-way volume was 1.577 billion m³. The integrated net over a complete M2 period was effectively zero.

Two floods and two ebbs under this single period sum to 5.114 million acre-ft. A USGS explanatory estimate of roughly four million acre-ft under the same constituent convention warrants further physical checks.

## Physics

The shared-face formulation conserves volume and dissipates energy as designed. A numerically balanced tide can still send too large a wave inland.

## Prediction

No forecast performance follows from algebraic checks. The separately scored tide and meter experiments did not meet the regional replacement tests.

## Decision

Retain the conservative numerical method as a research control, subject to independent observational tests.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

This tests a linear barotropic model in the frequency domain. It cannot establish agreement with individual tides, freshwater discharge, bed shear or velocity at a sensor depth. Positive energy loss does not ensure correct dissipation.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the conservative numerical method as a research control, subject to independent observational tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-budget-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-budget-20261229.json)
