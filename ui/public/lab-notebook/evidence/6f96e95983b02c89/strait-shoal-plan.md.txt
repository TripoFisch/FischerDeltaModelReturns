# Does a vector fit trained at the shoal also benefit from a channel calculation?

Can the unchanged method transfer to the Southampton Shoal meter and both of its supported depths?

## Design

Southampton Shoal at 37.91625° N and 122.42233° W is beside the modeled end of Central Bay. Verify the separation in UTM 10N, the direct segment against the registered water polygons and the solver trace against the existing Martinez replay. Without forwarding any Martinez coefficients, train at s08010 bins 4 and 2 separately on each meter’s prior three days. Use velocity at the downstream section of the first reach, positive toward San Pablo Bay, together with its local time derivative. Test the same gain, asymmetric and area alternatives as at Martinez. Preserve the nominal and depth-eligible subsets separately.

## Evidence and decision

Use the 25 previously registered pressure dates with the unforced extended route, 24-hour prelude and 96-hour warm-up. Keep the 10 December dates as a separate 48-hour panel. The inputs are the same 35 DWR histories and historical Point Reyes anomaly estimates used in the hydraulic response experiment. Use only past observations through 1 hour before the simulated launch, then repeat through 5 hours. Require 58 valid sensor readings in the preceding 72 hours. Keep each method on common support, plus a separate calendar requiring the 35-day meter reference. Never interpolate meter values.

Score east and north jointly as root mean squared length of velocity error, mean error length, signed flood bias and wrong direction when absolute observed flood velocity exceeds 0.1 m/s. Use the repository flood axis at each location. Require 70% of hours on each band and four launches per station per year. Compare the whole 14 days, first 48 hours, middle five days, week two and day 14 separately. A gain over the 35-day reference requires at least 1% on the full period and week two, no deterioration during hours 1–48 or day 14 and no increase in full-period direction mistakes for each year. Record what happens if any one full start is removed. For December report only the first 48 hours. Compare with published NOAA harmonic velocities at actual reading times. Limit any depth comparison to later-year samples with a downward beam and bin support under the original depth check.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Earlier transfer scores have been examined. All follow-up evidence is exploratory. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

A point velocity transfer is a local measurement model. It leaves flow, stage and continuity unchanged. A fit with a short history may favor particular tidal phases or an unusual meter environment.

The shoal lies near the channel end. The instrument samples a range of depth and channel location that is not represented by a section mean. Earlier deployments can lack precise depth evidence.
