# Do moving-depth pressure alternatives survive mixed tides and a second grid?

What survives when tidal range increases, an additional daily signal and a weather anomaly enter, or shoreline resolution changes?

## Design

Freeze the main comparison and all error criteria before scoring transfer. Retain the original velocity and adjusted velocity as separate controls. Use original-grid rows 97 through 602 at original quarter hours. The held scenario has a semidiurnal amplitude of 0.70 m and a diurnal amplitude of 0.20 m with phase π/3 and period 23.93447 h. Add a five-day pressure disturbance of amplitude 1,500 Pa and spatially smooth offshore-to-inshore gradient, including an inverse-barometer level at the open ocean. Use the earlier pressure-wave code and verify the forcing units and phase. Retain the same activated branch positions. This is a stress, not the weather on those dates.

As a geometric test, sample every fourth reserved row beginning with row 97 on the shoreline-refined mesh. Include the full mesh on a fixed subset if the 3 GiB limit permits. Use tide-response derivatives for each independent mode. Force the direct algorithm on any wet-mask change or disconnected forcing and record each affected interval. Do not regularize shallow depths to make an accelerated calculation pass.

Evaluate each old and new opening. Track the fraction of fully wet states qualifying for the candidate, anomalous velocities, weak-flow direction and the number of direct fallbacks. Record the same threshold failures and compare available-case errors and all-step cost, including setup. If the higher-degree space cannot be built cost-effectively, retain the direct and preconditioned comparisons.

## Evidence and decision

Accept transfer only if all input cases are supported by the direct reference and every accelerated calculation stays within the unmodified development gates, and if end-to-end time including setup decreases on the original reserved period. Record a comparison on eligible fully wet steps even if the entire cohort fails.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

The pressure scenario was chosen independently of actual meteorology. These are alternative forcings on already seen hydraulic inputs. They cannot be called a forecast holdout.
