# How does the inland tide depend on water stored east of the last modeled cell?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-load-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The inland boundary and friction strongly changed the northern tide. A uniform increase in drag hurt Redwood City and the Martinez current.

## Question

Does reflecting the tide at a distant boundary fix errors that a smaller grid cannot?

## Method

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

Keep the same control and test a blocked eastern passage, then a 24 km reflecting continuation with each last face’s own depth, width and linear friction. The extension length follows the scale of the two branches in the preceding corridor model, without fitting a tidal lag to measured data. Compare with a separate halving and doubling of the stress speed while leaving the outlet unchanged. Quantify sensitivity of the prism and volume flux. Each intervention changes one mechanism.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

Compare the 600 m rotating segmented geometry to the station-specific annual fit and published harmonic predictions. A crude control transmits the undistorted San Francisco signal to every site. Offset each generated series with its own earlier 72-hour mean measured residual. Leave the published tide unmodified. Compare RMSE, bias, centered shape and tidal range on simultaneous forecast files in each panel at hours 1–48, 49–168, week two, day 14 and the full period. Use an equal-weight mean of per-station RMSE. A separate inland score retains Martinez and Port Chicago. Keep the delayed, disjoint-date and finite-target sensitivities.

## Measured

Use the 600 m connected rotating solution as the physical control. Require a 1% lower 14-day and week-two station RMSE in the 2023, 2024 and 2021 replays, no site-band loss over 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and complete budget checks. Also compare with the local annual tide, published prediction and 15-term control. Beating a weaker calculation is no reason to replace a better gauge predictor. Keep each failed outcome visible.

## Results

Against 17.08 cm at five gauges in 2024, a sealed east end reached 32.45 cm and a 24 km reflecting continuation reached 29.73 cm. Halving the reference speed used in friction gave 24.38 cm. Doubling it gave 11.90 cm.

The stronger stress lowered Martinez error from 25.01 to 12.84 cm and Port Chicago from 28.96 to 14.80 cm. It raised Redwood City error from 13.06 to 17.17 cm. The first two days there worsened by 34.1%, far beyond the 5% limit.

Stronger stress also raised Martinez vector error from 36.28 to 44.60 cm/s in the 2024 comparison. The raw single-frequency inlet volume fell from 1.577 to 1.389 billion m³ per flood.

## Physics

Different reaches and variables respond differently to the same dissipation. A single damping speed confounds channel shape, local velocities and the eastern load.

## Prediction

Higher uniform stress improved the regional mean over the other physical calculation but failed the adverse-site test and still lagged the point control.

## Decision

Reject uniform retuning. Test a velocity-dependent loss and a measured downstream admittance on independent data.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

This sensitivity is not an independent identification of channel friction, an observed tidal reflection or a measured cross-channel difference. Pressure remains outside the astronomical calculation.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject uniform retuning. Test a velocity-dependent loss and a measured downstream admittance on independent data.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-load-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-load-20261229.json)
