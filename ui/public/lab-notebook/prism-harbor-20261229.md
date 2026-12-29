# Which western water touches the open ocean?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-harbor-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A second arm near Sausalito should not receive a separate copy of the offshore tide.

## Question

Does applying the entrance tide only to the channel under the Golden Gate improve a model that also includes Sausalito waters?

## Method

The first shifted throat failed its support rule. It included a second disconnected segment beginning at 37.8429° N north of the intended inlet. The main 600 m and 300 m grids passed. Before scoring either, keep the failed throat geometry documented and test two alternatives.

Keep the shifted forcing plane at the same easting. Protect all water north of 37.838° N and force only the continuous entrance channel south of 37.838° N. This separates the sheltered water from the Pacific tide. Retain all previously connected water outside the inlet. As an independent alternative keep the original cutoff and move the western plane just 1.2 km east of the main inlet. Require one connected wet segment for each valid entrance, no bypass to the west and no atmospheric forcing on disconnected bays. Do not cut through any dry pixel.

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

Reference every constituent to a unit harmonic at the offshore entrance. Normalize responses by the complex elevation at the San Francisco tide gauge, and drive them only with the prefit San Francisco annual astronomical coefficients. Reconstruct the same absolute UTC hours as in the prior experiments. A separate station-specific three-day mean offset uses earlier observations only and is outside the volume solution. Treat San Francisco as forced and Point Reyes as outside. The interior level targets are Alameda, Richmond, Redwood City, Martinez and Port Chicago. Never count a forcing gauge as evidence of success.

Use 09 UTC every third day from April 2 through October 17, 2023 and April 2 through December 15, 2024, plus the 14 non-overlapping 2021 weather dates. Reconstruct 336 hourly targets beginning one hour after the nominal start. Train the 56-mode annual tide on pre-2023 and pre-2021 observations respectively. Require unflagged earlier station levels at 85% or more of 59 days, 20 of 25 hours and 58 of 72 hours ending one hour before launch. Repeat with five hours of delay. Use matched eligible sites and hours for predictions, with at least 90% of measured targets in the band and four launches per site. Repeat on unflagged simultaneous hours and, separately, all finite target readings. Never estimate any level gain from a test record.

## Measured

Inspect segment coordinates and the resulting control volumes. No solution is evaluated at a section with more than one wet forcing segment, a dry outlet or any lost primary level gauge. A valid placement also needs complete energy and water budgets.

Use the 600 m connected rotating solution as the physical control. Require a 1% lower 14-day and week-two station RMSE in the 2023, 2024 and 2021 replays, no site-band loss over 5%, no higher first-48-hour or day-14 average, no loss on delayed, disjoint or all-finite results and complete budget checks. Also compare with the local annual tide, published prediction and 15-term control. Beating a weaker calculation is no reason to replace a better gauge predictor. Keep each failed outcome visible.

## Results

An attempted section 1.8 km farther inland encountered two unconnected forcing segments. The main entrance lay roughly between 37.8115 and 37.8337° N. The second segment reached sheltered water farther north. Neither segment was forced in the rejected geometry.

The two replacements kept a single mouth, respectively 2,520 m and 3,720 m wide. They retained observations and passed the energy and mass checks.

The 1.8 km and 1.2 km alternatives scored 17.16 and 17.10 cm in the five-gauge 2024 replay against 17.08 cm for the original expanded survey. Neither improved the other years.

## Physics

A harbor behind the coast is part of the interior water volume. An additional ocean forcing would change the boundary conditions.

## Prediction

Neither valid substitute improved accuracy. Small differences between these estimates are below the scale of other modeling uncertainties.

## Decision

Retain a single exposed inlet and the original expanded survey for research. Reject the double opening.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

Western placement is a sensitivity of the numerical boundary. Tide-gauge normalization still removes much of the effect of an unknown offshore amplitude.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain a single exposed inlet and the original expanded survey for research. Reject the double opening.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-harbor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-harbor-20261229.json)
