# Does the tide change how strongly daily heating reaches the bed?

Could thermal advection change the solar response over a repeating tide and explain part of the remaining water-temperature error?

## Design

After the first 2016 heat tests and before unsealing 2017, test a departure from additive periodicity. Begin with the registered mixed 48 hour relaxation. Separately allow daily solar mixing to vary with the inferred local semidiurnal thermal cycle. Use the two 24 hour harmonic terms times a 12.420601 hour wave normalized on pre-launch coefficients. Test both the wave and its quarter-cycle shift as interactions.

The products can imitate unrelated astronomical constituents and slow trends. Estimate only the interaction correction to the prelaunch residual, solving a ridge projection after removing the mean of the two columns. Use regularization 0.05 or 0.5 times the number of observations and hold the coefficients for the replay. Also try one distinct weather-mediated mechanism. Modulate the fitted 24 hour solar component by each predicted day’s range of air temperature divided by the forecast-median daily range, limiting the ratio to 0.5–1.5. Apply half or all of that range change.

Use the original masks and clocks. No depth, current direction or cloud measurement can be inferred from these regressions. The weather-mediated method uses complete day bins from the one forecast cycle. Do not use an observed daily range after launch.

## Evidence and decision

Keep local and weather-assisted selections separate. Apply the same acceptance criteria as the atmospheric reference study against mixed_relax. Archive all tests. Label nonqualifying low-error methods descriptive only.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

Two July training windows cannot identify nonlinear tidal currents. A change in solar heating, a change in the weather model grid or an unmodeled constituent could give the same signature.
