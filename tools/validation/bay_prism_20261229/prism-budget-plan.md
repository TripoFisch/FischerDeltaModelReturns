# Does the two-dimensional tide conserve exchanged water and wave power?

Can connected patches fill and empty with a shared water budget across the peninsula, narrows and inland passage?

## Design

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

For the rotating variant use a constant Coriolis factor at 38°N. Couple transverse discharges with a skew-symmetric matrix built from normalized velocities on adjacent faces. Its real contribution to net cycle-mean power must vanish. Compare no rotation and reversed rotation at the same frequencies and geometry, without changing friction. This is a rotating two-dimensional transport experiment. The compact state stores full volume and phase on separate connected water patches, without vertical salinity or direct validation of shear.

Test a straight prismatic tank with an analytical reflecting solution, an outgoing channel, one-dimensional reduction and rotation symmetry. Inspect the full 600 m model across all 56 astronomical modes. Where the model has a clear ocean boundary at the Golden Gate, report the M2 tidal prism and the net residual over a complete cycle. State the cross-section and forcing amplitude. Compare its scale to the published USGS order-of-magnitude estimate for tidal exchange without fitting to that estimate.

## Evidence and decision

Reject an affected run before predictive evaluation if normalized continuity, energy balance or momentum residuals exceed 1e-7 or an eigenmode has no stable gate response. Require positive friction loss, no incoming energy at a passive eastern cut and zero net exported volume for a complete harmonic cycle. Report numerical limits and the maximum residuals for every candidate. Any meter projection must remain outside the water budget.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

This tests a linear barotropic model in the frequency domain. It cannot establish agreement with individual tides, freshwater discharge, bed shear or velocity at a sensor depth. Positive energy loss does not ensure correct dissipation.
