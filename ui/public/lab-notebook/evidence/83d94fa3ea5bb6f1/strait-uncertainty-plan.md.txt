# How much gauge error could reverse the comparison?

If a tide level or velocity reading is wrong, how much would it have to change to erase the observed advantage?

## Design

Additional diagnostic registered after the transfer code freeze and before reviewing 2024 targets. Keep the prediction comparison fixed. For each station and exact target time collect all overlapping paired squared-error differences and the sum of differences between the two predictions. The quadratic observation terms cancel. A perturbation in one reading changes every launch that used it. Aggregate by actual timestamp first. Do not give the same reading conflicting signs.

Compute the smallest uniform bound on changes in the observations that can remove the sign of the total squared-error difference. Use an absolute level perturbation for stage and Euclidean speed perturbation for vectors. Compute the analogous threshold for a constant station bias and the sign after removing the single most influential target clock. Apply the same method to the hour-by-hour instrument scatter reported by NOAA for level readings. Mark absent scatter. It is the standard deviation of one-second samples, without an assumption about absolute instrument accuracy.

Use the full 14 days and first 48 hours with the original main coverage rules at every gauge for primary and secondary water and current candidates against the historical control, NOAA reference and equal-offset reference where supplied. Do not call unmatched current bins a verified external win. Keep repeated launches, finite readings and any missing cycles explicit. Conditional on the original inputs. Never replace a measured target or fit a correction to these margins.

## Evidence and decision

Show the radius in centimetres or centimetres per second and separate the physically stronger constant-bias case. Also report the impact of a hypothetical ±1 cm or 1 cm/s bound as a stress test, without making a claim about sensor accuracy. Stop short of measurement-error correction or model selection. A small margin makes the sign unresolved at that scale.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

A bad input gauge can affect a model initialization as well as the target. The check holds forecasts fixed and does not reconstruct that coupled effect. Bounding a possible perturbation is not evidence the error occurred.
