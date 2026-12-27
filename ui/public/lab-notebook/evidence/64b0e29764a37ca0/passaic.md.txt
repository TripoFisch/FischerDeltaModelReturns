# Can a changing upstream forecast help the Passaic?

Registered 27 December 2026 UTC at d7311609dd183e500ced58816b25f62d5afa3014, before
inspecting errors for this adjustment. Use the [locked common ledger
pairs](matched.md) and [archived NOAA issues](forecasts.json). The
original model largely holds the upstream flow. Trial a forecast of
the **change** propagated from Chatham. Never use downstream forecasts
as inputs. Each gauge's initial conditions are its own captured held
reading. Calibration is frozen. Do not change the published model.

Reuse the [Willamette propagation speed](../river_forcing_20261227/travel.md)
of 1.25 m/s with the [actual reach distances](../../../regions/ny-harbor/passaic.json).
Round the delays to the nearest hour. This gives 5 hours to Pine Brook
(24.2 km) and 11 hours to Little Falls (50.9 km). At each target shift
the Chatham forecast by the delay, subtract its value similarly delayed
at origin, and add that change to the station reading. Do not scale the
signal by drainage area. Changes in tributaries and withdrawals remain
unmodelled. Interpolate discharge between original points, holding the
first and last forecast values outside their span, and floor predicted
flow at zero. Use the held control alone if an input fails. Show exactly
where the final change arrives.

Use the [two age rules](protocol.md) independently. Require all four
starts and report both sites separately, first two and final two starts.
Report error and spread by day and band as in the [matched protocol](matched.md).
Also report the period up to final arrival, and following it. No external
skill claim based on older NOAA forecasts. For a further independent test
require at least 5% lower RMSE than **both** original and held controls
through the final arrival at both gauges on both splits for each age
rule. No band may be over 5% worse than either control on either split.
One start with fewer than half the original scheduled targets in a band
makes support incomplete. These tests are exploratory and overlap.
Keep the original model after any failure. No selection of lags or
other tuning on these events.
