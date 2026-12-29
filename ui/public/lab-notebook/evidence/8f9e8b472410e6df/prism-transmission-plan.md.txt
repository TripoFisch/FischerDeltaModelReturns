# Can one coastal tide predict five inner Bay locations through actual water paths?

How far does a prognostic two-dimensional solution carry the annual astronomical signal before a local station fit does better?

## Design

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

Compare the 600 m rotating segmented geometry to the station-specific annual fit and published harmonic predictions. A crude control transmits the undistorted San Francisco signal to every site. Offset each generated series with its own earlier 72-hour mean measured residual. Leave the published tide unmodified. Compare RMSE, bias, centered shape and tidal range on simultaneous forecast files in each panel at hours 1–48, 49–168, week two, day 14 and the full period. Use an equal-weight mean of per-station RMSE. A separate inland score retains Martinez and Port Chicago. Keep the delayed, disjoint-date and finite-target sensitivities.

## Evidence and decision

Success as a regional predictor requires at least a 1% reduction in whole-period and second-week error vs the station annual tide in 2023, 2024 and 2021, with no adverse station-band change beyond 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and passage of the separate water-budget tests. Report the 15-term control and published product separately. Retain a physical insight as such if it cannot compete with local forecasts. A limited comparison at a subset of stations cannot establish Bay-wide performance.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

Prelaunch station offsets apply after the conservative solve. They are unrestricted across stations and cannot provide a water-budget claim. A site without any gauge history cannot support this corrected absolute level.
