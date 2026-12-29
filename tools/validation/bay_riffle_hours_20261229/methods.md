# From sunlight to a sustained temperature

## A water parcel travelling to Robinson Riffle

Start with the [earlier geometry and energy balance](../bay_riffle_reach_20261229/methods.md). Treat the exposed water surface area A as 350,000 m² and assume an average active depth h of 0.6 m. Use the initial daily flow Q measured at the barrier and hatchery. The implied travel time is Ah/Q seconds. At a constant surface heat transfer coefficient K of 20 W/m² per °C and volumetric heat capacity C of 4.186 MJ/m³ per °C, the heat relaxation rate is K/(Ch) per second. The fraction of an upstream temperature change that remains at the riffle is exp(−KA/CQ). Travel time and attenuation respond to flow, but the assumed depth has no effect on total attenuation.

At each of 24 hourly observation times, average the air and sunlight encountered by a parcel over its previous travel time. Give each time segment its exact exponential weight. These weights and retained inlet heat must sum to one. Use the midpoint of each segment for the heat source and compare against a finer resolution. Short segments describe slowly varying forcing. They cannot reconstruct a missing subdaily weather signal.

Use the same daily solar geometry as in the earlier calculation. Use local noon at 12 fixed standard time as a simplifying assumption. Scale extraterrestrial radiation by 0.75 and absorption by 0.9 for the clear-sky scenario. Divide the absorbed flux by K to express it as a temperature forcing. A second scenario substitutes the earlier atmospheric range proxy for the fixed sky transmission. The air forcing uses only three samples of the dated GEFS control forecast per day. Interpolate periodically across each nominal day through the samples at 10, 16 and 22 hours on the fixed clock. The 10-hour sample is 30 hours after the weather initialization for water day one. The 22-hour sample of day 14 is 354 hours after initialization.

Subtract each 24-hour projected mean before adding the new hourly profile to the unchanged daily estimate. This isolates the effect of the forecast cycle. No later measured air, water or flow enters this calculation. A missing initial flow keeps yesterday's profile.

## Remove the incoming disturbance

The alternative subtracts a projected upstream temperature anomaly from the recent riffle pattern. Match each measured hour at FRA to ORF at the assumed travel lag. Interpolate between the two neighbouring hatchery readings and attenuate them as above. Use complete paired days among the last seven days, with a maximum lookback of ten days to obtain upstream readings. For each hour take the median across the available centred profiles, then centre the resulting pattern again. Test zero lag and adding instead of subtracting the upstream anomaly. The older hatchery temperatures enter these alternatives only. If no paired day is available use the downstream median, then a flat profile when no complete measured day is available.

## Exposure

The sixth-highest reading in a day exceeds 17.5°C exactly when six or more hours exceed that temperature. No assumption of a continuous six-hour episode is needed. Check runs of six hours separately. For each lead add the observed 2023 errors in this sixth-highest reading to the predicted value. The proportion above 17.5°C is the empirical event probability. Use the 10th and 90th percentiles for the band, and width plus ten times the distance outside it for the interval score.

Require all 24 observations for a daily exposure. Require seven complete days for the weekly total of hours and degree-hours above 17.5°C. The ±0.3°C scenarios perturb only verification observations. The ±5% discharge tests perturb only the inputs. These are stress tests. The actual instrument uncertainties may differ. Forecasts for successive starts overlap, so the number of positive forecast opportunities can be much larger than the number of distinct warm dates.
