# Can one coastal tide predict five inner Bay locations through actual water paths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-transmission-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The tide transmitted from San Francisco beat a uniform wave but was more than twice as inaccurate as the local annual tide in the 2024 test.

## Question

How far does a prognostic two-dimensional solution carry the annual astronomical signal before a local station fit does better?

## Method

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

The main run uses a uniform Manning value of 0.020, within the range in the earlier built-in corridor. Linearize the quadratic stress at 0.5 m/s, so the damping rate in s⁻¹ is gravity times Manning squared times that speed divided by hydraulic depth to the 4/3 power. This assumed speed lies between typical shallow and deeper tidal currents. Keep half and double the speed as sensitivities. Do not calibrate drag to observation scores. Treat model frequencies independently.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

Compare the 600 m rotating segmented geometry to the station-specific annual fit and published harmonic predictions. A crude control transmits the undistorted San Francisco signal to every site. Offset each generated series with its own earlier 72-hour mean measured residual. Leave the published tide unmodified. Compare RMSE, bias, centered shape and tidal range on simultaneous forecast files in each panel at hours 1–48, 49–168, week two, day 14 and the full period. Use an equal-weight mean of per-station RMSE. A separate inland score retains Martinez and Port Chicago. Keep the delayed, disjoint-date and finite-target sensitivities.

## Measured

Success as a regional predictor requires at least a 1% reduction in whole-period and second-week error vs the station annual tide in 2023, 2024 and 2021, with no adverse station-band change beyond 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and passage of the separate water-budget tests. Report the 15-term control and published product separately. Retain a physical insight as such if it cannot compete with local forecasts. A limited comparison at a subset of stations cannot establish Bay-wide performance.

## Results

At five sites, 14-day equal-station RMSE in 2024 was 33.67 cm for a uniform wave, 17.08 cm for the connected calculation, 8.23 cm for the NOAA published tide and 7.23 cm for the earlier annual fit. The forced gauge and Point Reyes were excluded.

The physical tide and local fit scored 16.99 versus 7.35 cm in 2023 and 18.66 versus 7.22 cm in 2021. In 2024, week-two errors were 17.01 versus 7.36 cm. Day 14 was 17.10 versus 7.90 cm.

The largest 2024 physical errors were Port Chicago at 28.96 cm and Martinez at 25.01 cm. Restricting to gauges whose actual survey pixel was wet still left a regional error of 18.96 cm.

## Physics

A shared basin tide can propagate inland on real water paths. Its phase, amplitude and channel speeds remain approximate. Local prior offsets belong to the gauges alone.

## Prediction

The hydraulic prediction failed the local annual control on every test year. Published harmonic tables do not establish an issued-model comparison.

## Decision

Keep the local annual tide as a point benchmark and reject its replacement by this single-boundary calculation.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

Prelaunch station offsets apply after the conservative solve. They are unrestricted across stations and cannot provide a water-budget claim. A site without any gauge history cannot support this corrected absolute level.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the local annual tide as a point benchmark and reject its replacement by this single-boundary calculation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-transmission-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-transmission-20261229.json)
