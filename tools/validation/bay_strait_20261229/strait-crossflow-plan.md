# Which part of the level wave matters to a current meter?

Does the tide carried across a channel still improve a current once its short-record harmonics resolve overtides?

## Design

In the 2023 development sample, adding level and filling rates to the ordinary current harmonics improved both supported stations. Test the same residualized terms over the wider 35-day current basis. Two physically distinct checks will test whether information is hydrographic. The first uses only the harmonic gradient and the rate of the sum, corresponding to pressure and area filling. The second augments the gradient and rates with nonlinear terms for area variation and stronger flow in one direction. Preserve the same 12-hour velocity relaxation and observed history.

Use a more radical depth check at every downward-looking station with simultaneous bins 2 and 4. Fit the mixed level-plus-ordinary predictor of their average current. Fit the difference by only the five principal tidal constituents M2, S2, N2, O1 and K1 plus a mean shear. Fit each component separately on their common 35-day history. Reverse the decomposition and compare at each exact bin and time. Report the reduced common coverage. Do not substitute one bin for the other.

## Evidence and decision

Use the four active PORTS stations s06010, s08010, s09010 and s10010, historical hourly subsamples of the native six-minute clock. Keep bin 16 at side-looking Martinez and bin 4 at all three downward-looking meters. Report a second depth panel at bin 2 for each downward-looking meter. No direct current score at prediction-only Golden Gate. Compare only at exactly matched timestamps. Query NOAA’s speed/direction series at the same minute, convert centimetres per second and bearings to true east and north and compare vector RMSE, vector MAE, along-flood bias and wrong-direction fractions above 0.1 m/s measured along-axis. Report meter-clock changes. Use a strict vertical comparison only where station, predicted depth within half a bin and current deployment match. Keep other cases diagnostic.

Launch at 09 UTC every third day from September 6 to October 17, 2023 then separately May 7 to December 15, 2024. Use 35 days ending at least one hour before issue, the prior 72 hours for offset, 60% valid historical hours and at least 36 recent measurements. No other deployment can supply history. Each target hour contains the native reading in (h−1,h] exactly. No interpolation. Report every missing arm, require 70% of observation hours for each comparison, and repeat with a five-hour input delay. Give stations equal weight. The development record is short and has outages. Test whole 14 days, first 48 hours, week two and day 14 with a 15-day subset and 1% relative RMSE improvement requirement in the whole and week two, no increase in first 48 hours or final day, no >5% site loss and improvement on spaced and late-input starts. Hold, zero, and NOAA published current predictions remain references. No external win across stations where the site or depth condition fails. State incomplete coverage and do not infer a current forecast for unmeasured sections.

Require a gain over the already studied mixed ordinary current with matching observations. For two depths require that both improve in both years at the stations where both pass the coverage rule. With fewer than two such sites in transfer defer any recommendation.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Velocity shear can change with freshwater flow and weather. Two discrete samples cannot represent an entire profile. A shared component is an assumption to test.
