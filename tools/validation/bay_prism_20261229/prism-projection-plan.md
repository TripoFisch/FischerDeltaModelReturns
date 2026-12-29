# Can a short meter history recover a local velocity from the two-dimensional tide?

Do a model velocity and its acceleration explain a sensor's reversal better than fitting weeks of meter tidal cycles?

## Design

Use NOAA currents at s06010 bin 16 and s08010, s09010 and s10010 bins 4 and 2. Keep each bin separate and the original instrument minute in every UTC hour. Follow the prior 09 UTC launch calendar, every 72 hours from September 6 through October 17, 2023 and May 7 through December 15, 2024 inclusive. Use the original depth and deployment flags, rating nominal comparisons separately from matched vertical support. Mark all unavailable periods. No 2021 meter evaluation.

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

Keep the discharge calculation exactly unchanged. Project the modeled velocity onto the documented flood axis. Compare a regression using that component alone, one adding the centered hourly model acceleration, one using the full two-component modeled velocity, one using both components with both derivatives and one using a local modeled surface and its derivative. As an independent control use the local pair of astronomical gauge curves and their derivatives from the previous study. Compare the four local records and depth bins with the fixed mixed predictor. Check whether a point estimate improves at a cost to reversal counts.

Repeat the earlier 35-day single-meter control and mixed wave estimate, holding at least 60% of the history and 36 recent hours. For new projection trials use at least 58 observations in the preceding 72 hours, no later than one hour before launch, then repeat ending five hours early. Solve for east and north axes together with a constant intercept, rejecting rank loss or condition numbers above one million. Use model solutions as covariates, never observed levels after launch. Test each model at the instrument's native clock rather than interpolating a forecast to fit a target. Include a held-reading baseline and the unaltered published current harmonic where matched.

## Evidence and decision

At every supported bin compare vector RMSE and wrong direction when observed speed along the nominal flood bearing exceeds 10 cm/s. Require 70% common hourly data for each launch and horizon and at least four scored launches per bin. Report hours 1–48, days 3–7, week two, day 14 and the entire forecast. Compare additional subsets with the original published harmonic on exact clock and bin matches. Each latitude pair has a different local east and north. Never use a forecast at another location.

Require at least 1% improvement in whole and second-week vector RMSE over the earlier mixed predictor at every supported study bin, no first-48-hour or day-14 increase and no worse wrong-direction rate overall. Require continued advantage with five hours of latency and disjoint starts every fifth issue when four such starts exist. Flag the supported months and measurement types that fail these conditions. No point improvement can be interpreted as a better volume estimate.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

The PORTS meter samples a specific depth and nearby flow, not a full cross section. A fitted mapping to each point cannot establish a direction or magnitude for all water in a grid cell.
