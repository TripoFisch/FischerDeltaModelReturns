# Does a nonlinear bed stress law carry a tidal reversal across seasons?

Can the measured layer response be reproduced without importing the residual current from a different station?

## Design

Use the same first and second UTC fortnights as the outlook. Drive two equal-volume layers with the observed mean only. Compare identical velocities, the original Roe residual fit, a locally estimated velocity and acceleration with residual, and a tidal-phase alternative fitted to the observed shear. Test the unseen May records with every law already frozen.

Integrate bottom drag proportional to the signed square of the lower velocity, with a depth scale from the measured bin column and a positive damping rate for upper-lower velocity differences. Compare zero additional exchange forcing with one constant inferred for the first fortnight only. Fit the positive bed and mixing coefficients in the first fortnight by a bounded search in the measured integrated tendency. A second high-risk option lets mixing scale with the magnitude of the moving mean. The constant term absorbs all unrepresented gradients and flow structure, so it cannot establish a measured pressure.

Use implicit time stepping, reset shear to zero after gaps and at the start of the test, and remove a common one-hour warm-up after every reset. Check identical time support, mean closure, discrete balance and sign of the drag work. Record adverse timing outcomes separately by direction. Do not assume harmonic coincidence means every reversal happens earlier at depth.

## Evidence and decision

Require at least 80% valid support in both fortnights. Require lower RMS error and lower jointly matched reversal error in both directions than the equal-velocity control, at least twelve paired events in each direction, and no reduction in matched events on both fresh May tests. Maintain layer-average errors below 10⁻¹² m/s and never report a hydraulic, pressure or forecast gain from a measured mean input.

## Calendar and protection

Public NOAA history for Roe Island Channel, Middle Point and Carquinez Strait from 1–28 August 2013, Hudson River Entrance from 1–28 September 2019. Public USGS CM24, CM31 and TOL instruments from 1–28 August 2021, January 2022 and August 2022. All are earlier development records. Reserve 1–28 May 2022 at CM24 and CM31 as separate temporal checks on previously unseen velocity records from the same archive, with no TOL observations expected. For each 28-day period estimate all site parameters using only the first fourteen UTC days. Freeze methods before opening any May data. Score days fifteen through twenty-eight without retuning and show unsupported blocks. Preserve every salt, gate and 2025 holdout. Use revision ff65dbf725efdc0de619ea33758be256a3dae82b. Run on one CPU with 2 GiB in private scratch. Do not publish raw data.

## Limits

An initial vertical velocity profile and the measured future depth mean come from the same acoustic instrument. The estimated forcing and damping need independent physical corroboration before use in a model.
