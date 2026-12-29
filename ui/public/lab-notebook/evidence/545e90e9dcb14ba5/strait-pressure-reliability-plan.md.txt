# Should a two-week tide rely less on distant weather?

If deterministic pressure is useful early and unreliable later, can the next week keep a smaller, safer contribution?

## Design

Keep both original and shifted pressure calendars and the unchanged 24-hour memory experiment. Use a single weight for all stations and launches. The first alternative damps the entire pressure departure from the measured 72-hour background with a seven-day e-folding time. Another linearly fades it to zero by the end of day 14. Both return toward the original tide with measured background as forecast uncertainty grows.

A physically different alternative expects the weather to return to earlier seasonal conditions. Gather NOAA air pressure at San Francisco from January 1 to December 28 of 2022 only. Require at least 75% of six-minute readings per calendar month, after rejecting flagged values. Fit one annual sine and cosine to twelve equally weighted monthly means. Fade the GEFS contribution toward this smooth seasonal pressure using the same seven-day e-folding time, preserving the earlier 72-hour mean pressure reference. The single earlier year is a prior, with no fitting to tide errors.

## Evidence and decision

Repeat the six-station, seven-station and independent-station calendar tests. Predeclare the primary comparison as the union of all 25 dates at independently available stations with four complete launches per year in every scoring band. The six-station overlap remains a sensitivity. Require both years to improve 14-day and week-two mean RMSE by at least 1% against the unchanged 56-line fit, no early or day-14 losses, no station or band worsening over 5%, and a whole-record gain when each launch is removed. Report both earlier calendars separately even when support is missing. Keep the original full-pressure correction in every panel. Reject a production change based on these already reviewed outcomes.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Weighting the control forecast by a fixed horizon approximates growing atmospheric uncertainty. A single 2022 pressure record cannot establish climate. The historical pressure field is one weather forecast, and all model decisions here need later validation.
