# Can a remote water-level wave predict a channel current?

Do stage gradients and storage in a corresponding branch supply better velocity timing than repeating constituents from a short local meter record?

## Design

Construct a stage-driven current proxy on the 2022 nodally modulated broad water tide with Mf and MSf. Martinez uses the Martinez and Port Chicago pair. Southampton Shoal uses San Francisco and Richmond. Oakland Outer and Inner Harbor use San Francisco and Alameda. The gradients are tide differences in a fixed orientation. A constant absorbs each datum separation.

First estimate two current components by linear regression on both predicted stages and their centered rates of change. The second path adds the squared difference and the product of the stage sum with its rate of change as indicators of cross-sectional asymmetry. The third projects those predicted rates and differences off the resolvable recent current harmonics, retaining the independent component only, then adds that component to the extension. Stage curves use only the fixed 2022 astronomical reconstruction. No observed levels after the launch set any candidate. A response is estimated separately for each meter on the same 35 prior days.

## Evidence and decision

Use the four active PORTS stations s06010, s08010, s09010 and s10010, historical hourly subsamples of the native six-minute clock. Keep bin 16 at side-looking Martinez and bin 4 at all three downward-looking meters. Report a second depth panel at bin 2 for each downward-looking meter. No direct current score at prediction-only Golden Gate. Compare only at exactly matched timestamps. Query NOAA’s speed/direction series at the same minute, convert centimetres per second and bearings to true east and north and compare vector RMSE, vector MAE, along-flood bias and wrong-direction fractions above 0.1 m/s measured along-axis. Report meter-clock changes. Use a strict vertical comparison only where station, predicted depth within half a bin and current deployment match. Keep other cases diagnostic.

Launch at 09 UTC every third day from September 6 to October 17, 2023 then separately May 7 to December 15, 2024. Use 35 days ending at least one hour before issue, the prior 72 hours for offset, 60% valid historical hours and at least 36 recent measurements. No other deployment can supply history. Each target hour contains the native reading in (h−1,h] exactly. No interpolation. Report every missing arm, require 70% of observation hours for each comparison, and repeat with a five-hour input delay. Give stations equal weight. The development record is short and has outages. Test whole 14 days, first 48 hours, week two and day 14 with a 15-day subset and 1% relative RMSE improvement requirement in the whole and week two, no increase in first 48 hours or final day, no >5% site loss and improvement on spaced and late-input starts. Hold, zero, and NOAA published current predictions remain references. No external win across stations where the site or depth condition fails. State incomplete coverage and do not infer a current forecast for unmeasured sections.

Report ill-conditioned and unsupported inversions. Require any improvement also against the frozen broader current fit before recommending a velocity transfer test.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

This diagnoses local motion with tide rates, not a depth-resolved discharge budget. A shore gauge gradient is an approximate driver. A slowing current may turn through a different bearing than its flood-axis projection.
