# Can a pair of reconstructed tides predict current after a short instrument history?

Can a three-day velocity fit transfer beyond the hydraulic corridor if we replace the channel predictor by two local tidal waves?

## Design

Retain the 2022-based astronomical reconstructions at each original station pair for Martinez, Southampton Shoal, Oakland Outer and Oakland Inner. Use the two local levels and their centered rates of change to predict both velocity components at the meter’s exact clock. Train the earlier 72 hours separately at each meter and bin. Check a reduced fit to the mean of the two levels and its derivative, plus a nonlinear alternative with squared head difference and mean-stage times filling rate. These are local proxies. No model channel is routed into either Oakland approach.

Compare to the existing 35-day mixed fit at all of its predeclared starts, using the per-bin 72-hour eligibility rule and preserving both the one- and five-hour input gaps. Keep the 25 seasonal and 10 short December cases separate for a matched diagnostic relative to the hydraulic projections at Martinez and Southampton Shoal. No additional observations or input years. On the more frequent original starts report a 15-day spacing check anchored to the first scheduled launch.

## Evidence and decision

Score east and north jointly as root mean squared length of velocity error, mean error length, signed flood bias and wrong direction when absolute observed flood velocity exceeds 0.1 m/s. Use the repository flood axis at each location. Require 70% of hours on each band and four launches per station per year. Compare the whole 14 days, first 48 hours, middle five days, week two and day 14 separately. A gain over the 35-day reference requires at least 1% on the full period and week two, no deterioration during hours 1–48 or day 14 and no increase in full-period direction mistakes for each year. Record what happens if any one full start is removed. For December report only the first 48 hours. Compare with published NOAA harmonic velocities at actual reading times. Limit any depth comparison to later-year samples with a downward beam and bin support under the original depth check.

Report each eligible instrument separately and with equal instrument-bin weight. Do not let a gain at one location hide a failure at another. Any global transfer claim requires all eligible bins to meet the gain rule. Retain data-poor locations as unavailable.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Earlier transfer scores have been examined. All follow-up evidence is exploratory. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

A point velocity transfer is a local measurement model. It leaves flow, stage and continuity unchanged. A fit with a short history may favor particular tidal phases or an unusual meter environment.

Astronomical inputs cannot represent independent water management, wind or salinity-driven currents. The native starts overlap and are not independent.
