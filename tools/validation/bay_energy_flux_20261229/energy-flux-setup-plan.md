# Did wind or changes in sea level explain the missed current off Cape Henlopen?

Registered December 29, 2026 UTC before evaluation.

A difference in daily average flow drove much of the turning model loss. Can observations from a nearby shore gauge identify a plausible forcing?

Request NOAA CO-OPS verified hourly water levels and hourly astronomical predictions with matched datum, and wind observations in metric units. Keep the original requests and input digests. Derive setup from measured minus predicted level, add its change over six hours and average wind stress proxies over the previous six hourly readings along and across the channel. Use wind direction as the direction the wind comes from. Predict the final training week with the 21-day signed current fit and regress paired current residuals on the setup pair, wind pair and their combination separately. Standardize each feature by the calibration week spread, use an intercept and ordinary least squares. Add the centered response only to the 28-day forecast. Diagnose the result with the actual later weather and setup separately, clearly labelled as hindsight. Also report their correlation with the common axial velocity error.

Require at least 80% matched hourly support in calibration and testing, a better two-depth along-channel error at Cape Henlopen and across both groups, no loss above 5% and a lower error in the 25-hour moving average at the Cape. Try both sources separately even if the combined rule fails. Record missing products without substituting gauges. Hindsight can motivate a future archived-weather test only.

Use the four June 2012 San Francisco surveys SFB1205 through SFB1208 with NOAA station 9414290, and DEB2101 and DEB2102 with Lewes 8557380 for their own 2021 dates. Each earlier 28-day record supplies a 21-day fit and a seven-day calibration. Verify on the original 14-day window, solely as development. Public historical observations are final products, with no claim that they were issued at that time. Keep all data at UTC, shore winds separate from offshore currents and gauge predictions separate from measured sea level. No DSM2 counterpart or new holdout.
