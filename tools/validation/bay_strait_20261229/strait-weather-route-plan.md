# Does the offshore weather correction travel through the inlet?

Does the offshore weather correction travel through the inlet?

## Design

Inject a common pressure correction at San Francisco only after launch and run the native hydraulics. Use the independently registered seven-day damping on a 24-hour pressure response, linearly interpolating between hourly values on the 900-second solver clock. Ramp from zero correction at issue to the calculated first-hour value. Leave both earlier spinup periods unchanged.

Compare the pressure addition against each exact unforced geometry from the two-shore trial. Test the complete undamped pressure correction and a linearly fading correction on the original extended geometry separately as alternatives to the exponential weight. The forward pressure field comes only from the recorded forecast. Keep public references and the measured pressure check distinct.

## Evidence and decision

Retain the original 12 seasonal launches plus the 13 shifted GEFS starts, no overlapping 14-day targets. Keep DWR hourly Freeport and Vernalis flows under a fixed PST interpretation and the same checks as the separate archive comparison. Require exact UTC overlap, a common valid 90% of each target band for stage, no clipping or interpolating observed records, at least four usable launches per year and one decision per year. Keep original and shifted calendar summaries. Every comparison on previously viewed years is developmental.

Compute absolute and centered RMSE, MAE and signed bias for both stations. Derive matched head difference on NAVD88, positive from Martinez to Port Chicago. Require 1% station-mean gain over the designated parent on all 14 days and week two, no increase in the first 48 hours or day 14, no 5% station or band increase and a full-period gain with each launch removed. Reject a transferred improvement if any arm fails hydraulically. Keep non-matching cases visible. Compare to each independently reconstructed local 56-line tide and the published harmonic, with no absolute rival claim where support differs.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The gauge location and measurement support differ from the hydraulic sections. Velocity errors against a side-facing beam cannot validate section discharge. Two prior years and one reduced corridor do not establish regional transfer.
