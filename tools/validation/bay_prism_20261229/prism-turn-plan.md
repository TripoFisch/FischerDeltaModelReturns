# Does Earth’s rotation change which side of the Bay gets the strongest tide?

Does the sign of the Coriolis term help the predicted phase, or does the coast alone already supply the useful effect?

## Design

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

For the rotating variant use a constant Coriolis factor at 38°N. Couple transverse discharges with a skew-symmetric matrix built from normalized velocities on adjacent faces. Its real contribution to net cycle-mean power must vanish. Compare no rotation and reversed rotation at the same frequencies and geometry, without changing friction. This is a rotating two-dimensional transport experiment. The compact state stores full volume and phase on separate connected water patches, without vertical salinity or direct validation of shear. A rotational interpretation requires that the correct sign beat no rotation and the opposite sign across years with no adverse budget effect.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

Compare the 600 m rotating segmented geometry to the station-specific annual fit and published harmonic predictions. A crude control transmits the undistorted San Francisco signal to every site. Offset each generated series with its own earlier 72-hour mean measured residual. Leave the published tide unmodified. Compare RMSE, bias, centered shape and tidal range on simultaneous forecast files in each panel at hours 1–48, 49–168, week two, day 14 and the full period. Use an equal-weight mean of per-station RMSE. A separate inland score retains Martinez and Port Chicago. Keep the delayed, disjoint-date and finite-target sensitivities.

## Evidence and decision

Use the 600 m connected rotating solution as the physical control. Require a 1% lower 14-day and week-two station RMSE in the 2023, 2024 and 2021 replays, no site-band loss over 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and complete budget checks. Also compare with the local annual tide, published prediction and 15-term control. Beating a weaker calculation is no reason to replace a better gauge predictor. Keep each failed outcome visible.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

This sensitivity is not an independent identification of channel friction, an observed tidal reflection or a measured cross-channel difference. Pressure remains outside the astronomical calculation.
