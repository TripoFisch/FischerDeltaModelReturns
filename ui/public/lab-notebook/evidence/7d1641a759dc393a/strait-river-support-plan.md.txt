# Can a second discharge archive support the inland tide test?

If the federal discharge archive is unavailable, can California’s hourly series reproduce the same inland tide sensitivity?

## Design

USGS supplied both approved site windows on only seven dates before rate limiting. Keep that original experiment immutable. In a separate calculation use only the CDEC hourly flow product at FPT for Freeport and VNS for Vernalis. Confirm provider, site codes, units, quality flags, and one value per hour. No scaling to match either station.

Check the two plausible UTC interpretations of Pacific labels against available USGS records, independently of the tide comparison. Primary labels are fixed Pacific Standard Time. The alternative uses local daylight time only in April through September. Stop at midnight on the launch day in both interpretations to keep the hourly inputs at least one hour before launch. Require twenty of the preceding twenty-five hours and positive mean discharge. Count missing and flagged records. Keep the original archive and each alternate provider separate.

## Evidence and decision

Evaluate 25-hour mean differences and exact matched-clock USGS differences on all overlapping station records. Require a median absolute mean-discharge difference no larger than 10% at both stations before considering this archive a reasonable proxy. A time shift cannot resolve rating or vintage differences. Each result must stay separate from the original USGS experiment.

Run the same native controls, all three storage treatments, both time steps, fixed forecast dates, thresholds, Port Chicago support and matched SFBOFS horizon from the corridor and flats plans. For the daylight sensitivity repeat the entire seasonal comparison. Winter times agree by construction. Withhold any claim of transfer if the results depend on clock choice or change direction between available USGS and CDEC controls.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Hydrologic flows in the California archive can differ from federally approved flows by revision, telemetry, rating curves and clock conventions. A comparison to the same measurement office cannot establish independent hardware accuracy.
