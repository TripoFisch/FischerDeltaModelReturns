# Where should the Bay stop at its tributaries and the open sea?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-cuts-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The shortened box scored better in the north while including an extra shallow outlet and truncating tidal water.

## Question

Does ending a mesh at a shallow water body or across a tributary materially affect its tidal transfer?

## Method

The original safety check stopped all hydraulic calculations because four connected wet samples reached the western outer grid limit. Their latitudes are 38.1557–38.1573° N. The same test with the mapped mask retained all four. These are north of San Pablo Bay, well away from the Pacific opening. The survey also shows a connected western mouth extending south of the originally marked boundary and an eastern cut through a northern shallow side bay beside the main channel. Use these findings to test two different physical extents and a separate inlet section before scoring measurements.

Keep the archived 60 m sample, depth and four-neighbor rules. For the limited control, keep the initial domain, require zero western boundary contacts below 38° N, record contacts farther north as closed tributary ends and force all wet western mouth faces from 37.77 to 37.845° N. Use this as a truncation sensitivity only. Independently expand the western limit by 6 km, the northern limit by 18 km, and the eastern limit by 3 km. The first two moves admit more of the tributary channels. The third places the eastern opening beyond the shallow area north of the ship channel. Only faces between 38.03 and 38.06° N open to the east. Keep remaining edge pixels closed and count them. The expanded geometry is the primary physical test.

For a second alternative move the western forcing plane 1.8 km farther east in the expanded grid, closer to the Golden Gate throat. Impose the same harmonic normalization at San Francisco and compare gate width, section, tidal prism and interior signals. Keep the separately registered 300 m, mapped and merged-patch tests on the primary expanded grid. A mapped-water restriction must cover this larger area. Use the unclipped display shoreline after appropriate local clipping.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

## Measured

Check that all full-resolution wet samples and shoreline classifications in the unchanged overlap are identical. Record omitted side outlets, spatial references, section widths, bed area, coastal support and any lost stations. Require one continuous west inlet and positive eastern conductance in the primary geometry. Reject any western escape below 38° N outside the prescribed inlet, dry inlet, missing connection to Martinez or Port Chicago, or omitted flow-budget check. Keep any physically invalid geometry out of predictive comparisons. Compare valid alternatives against the main 600 m solution with the same level and current checks.

Use the 600 m connected rotating solution as the physical control. Require a 1% lower 14-day and week-two station RMSE in the 2023, 2024 and 2021 replays, no site-band loss over 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and complete budget checks. Also compare with the local annual tide, published prediction and 15-term control. Beating a weaker calculation is no reason to replace a better gauge predictor. Keep each failed outcome visible.

## Results

Extending the west, north and east sides by 6, 18 and 3 km retained exactly the same overlapping survey pixels and mapped flags. The primary mouth measures 3,780 m across. No coast path leaked around this section.

The shortened test retains 1,116.23 km² and exposes 3,600 m of eastern aperture. The expanded case has 1,132.65 km² and a 1,560 m eastern opening. The new throat attempt exposed two wet entrance segments and was withheld.

The shorter case lowered mean station RMSE from 16.99 to 15.69 cm in 2023, 17.08 to 15.78 cm in 2024 and 18.66 to 17.30 cm in 2021. Its 2024 errors improved at two northern gauges and rose slightly at the other three. The 2024 local annual fit scored 7.23 cm.

## Physics

The shorter domain truncates northern water and opens another eastern pathway. Its score cannot isolate the real mechanism behind the lower error.

## Prediction

It passed the registered comparisons against the expanded hydraulic control on all three calendars. It still trailed the local annual tide. The short case is useful evidence of outlet sensitivity.

## Decision

Keep the wider survey. Investigate storage and return flow upstream instead of shifting the edge to reproduce a lower error.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

The geographically expanded geometry addresses a boundary diagnosis. No forecast results for the candidate hydraulic calculation have been inspected. Closing the last modeled tributary cell neglects tidal storage farther inland.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the wider survey. Investigate storage and return flow upstream instead of shifting the edge to reproduce a lower error.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-cuts-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-cuts-20261229.json)
