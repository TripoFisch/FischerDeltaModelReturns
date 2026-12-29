# Does Earth’s rotation change which side of the Bay gets the strongest tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-turn-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Correctly signed rotation reduced average gauge error in all three replays, with an exception in South Bay.

## Question

Does the sign of the Coriolis term help the predicted phase, or does the coast alone already supply the useful effect?

## Method

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

For the rotating variant use a constant Coriolis factor at 38°N. Couple transverse discharges with a skew-symmetric matrix built from normalized velocities on adjacent faces. Its real contribution to net cycle-mean power must vanish. Compare no rotation and reversed rotation at the same frequencies and geometry, without changing friction. This is a rotating two-dimensional transport experiment. The compact state stores full volume and phase on separate connected water patches, without vertical salinity or direct validation of shear. A rotational interpretation requires that the correct sign beat no rotation and the opposite sign across years with no adverse budget effect.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

Compare the 600 m rotating segmented geometry to the station-specific annual fit and published harmonic predictions. A crude control transmits the undistorted San Francisco signal to every site. Offset each generated series with its own earlier 72-hour mean measured residual. Leave the published tide unmodified. Compare RMSE, bias, centered shape and tidal range on simultaneous forecast files in each panel at hours 1–48, 49–168, week two, day 14 and the full period. Use an equal-weight mean of per-station RMSE. A separate inland score retains Martinez and Port Chicago. Keep the delayed, disjoint-date and finite-target sensitivities.

## Measured

Use the 600 m connected rotating solution as the physical control. Require a 1% lower 14-day and week-two station RMSE in the 2023, 2024 and 2021 replays, no site-band loss over 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and complete budget checks. Also compare with the local annual tide, published prediction and 15-term control. Beating a weaker calculation is no reason to replace a better gauge predictor. Keep each failed outcome visible.

## Results

The main 600 m mesh scored 17.08 cm in 2024. Omitting rotation gave 17.60 cm and reversing it gave 17.98 cm. The same order held in 2023 at 16.99, 17.52 and 17.90 cm and in 2021 at 18.66, 19.18 and 19.53 cm.

Four of the five 2024 sites improved over no rotation. Redwood City worsened by about 0.20 cm. Removing rotation also raised mean week-two RMSE by about 3.1%.

The antisymmetric numerical coupling did no measurable real work within the tolerance. Reversing rotation in the symmetric test channel reflected the transverse response.

## Physics

The direction of the rotation term is supported by the checks on work, symmetry and three regional means. A paired cross-bay pressure gradient has not been directly observed in this experiment.

## Prediction

Rotation improved the internal hydraulic comparison. The local annual fit was still much closer to the gauge measurements.

## Decision

Retain the correct sign of rotation in the research calculations. Neither removing it nor reversing it is a regional fix.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

This sensitivity is not an independent identification of channel friction, an observed tidal reflection or a measured cross-channel difference. Pressure remains outside the astronomical calculation.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the correct sign of rotation in the research calculations. Neither removing it nor reversing it is a regional fix.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-turn-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-turn-20261229.json)
