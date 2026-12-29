# What do disconnected channels and mapped banks do to tidal skill?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-walls-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

More grid cells, a harder shoreline mask and merging channels inside a cell all failed to improve gauge predictions broadly.

## Question

Can apparent improvements from a grid choice survive an independent shoreline or a finer grid?

## Method

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

Within each square control volume, label separate four-connected patches before aggregation. A patch has its own surface storage and can communicate across an edge only through a pair of adjacent wet pixels. A passage takes its section from the sum of face widths times the harmonic mean of the two pixel depths. Compare 600 m and 300 m aggregation. Test a 600 m single-patch shortcut, with dry cuts inside a square ignored but no new face crossing, and 600 m with the wet survey restricted to the mapped shoreline. Count surface area and water below the reference plane. Check both against totals on the retained 60 m pixels. Compare connected 600 m control against each other geometry. Keep fixed landing positions and the same physical equations, even if a gauge loses wet support. Measure changes to support and budget separately from skill changes.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

Compare the 600 m rotating segmented geometry to the station-specific annual fit and published harmonic predictions. A crude control transmits the undistorted San Francisco signal to every site. Offset each generated series with its own earlier 72-hour mean measured residual. Leave the published tide unmodified. Compare RMSE, bias, centered shape and tidal range on simultaneous forecast files in each panel at hours 1–48, 49–168, week two, day 14 and the full period. Use an equal-weight mean of per-station RMSE. A separate inland score retains Martinez and Port Chicago. Keep the delayed, disjoint-date and finite-target sensitivities.

## Measured

Use the 600 m connected rotating solution as the physical control. Require a 1% lower 14-day and week-two station RMSE in the 2023, 2024 and 2021 replays, no site-band loss over 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and complete budget checks. Also compare with the local annual tide, published prediction and 15-term control. Beating a weaker calculation is no reason to replace a better gauge predictor. Keep each failed outcome visible.

## Results

The 2024 mean error was 17.08 cm for the connected mesh, 17.37 cm after refining 600 m to 300 m, 17.32 cm after imposing the display mask, and 17.04 cm when each square was treated as one patch.

Merging water in the same square erased the separate paths represented in 145 cells. Its small apparent error decrease missed the 1% threshold in every year. Directly applying the display mask removed 8.63 km² of connected water.

Refining the connected mesh preserved exactly the integrated wet area and essentially identical water volume. None of the variants met the regional improvement test.

## Physics

Resolving a dry separation inside one square avoids an artificial exchange. Finer sampling of the same chart cannot establish actual bank level or roughness.

## Prediction

The small gain from merging disconnected channels is insufficient and physically questionable. No gauge gain supports a stricter mask or finer solver here.

## Decision

Keep separate water patches as a research safeguard. Do not merge dry cuts or apply a visual mask as a bed correction.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

This sensitivity is not an independent identification of channel friction, an observed tidal reflection or a measured cross-channel difference. Pressure remains outside the astronomical calculation.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep separate water patches as a research safeguard. Do not merge dry cuts or apply a visual mask as a bed correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-walls-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-walls-20261229.json)
