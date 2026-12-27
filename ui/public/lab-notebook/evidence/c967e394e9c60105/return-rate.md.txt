# Does the expected salmon return improve catch estimates at Buoy 10?

Registered December 27 UTC at c0992092dba56e9cf40cfc0ba4414fa82eaa43da.
The [longer source screen](protocol.md) failed. This separate
experiment uses only the nine consecutive years with a verified
preseason planning estimate. We already know the catch and tide
findings from the [first studies](../buoy10_20261227/README.md)
and [later check](../buoy10_confirmation_20261227/README.md).
We saw the forecast inputs and counts of suitable dates when checking
coverage. None of the periods provides a new blind test.

## Forecasts available before fishing

Use all seven state stock groups together, once per year, from the
dated planning packets identified in [support.json](support.json).
Keep that first full planning number through August. Never use a
return count, in-season update, subsequent change, another year's
forecast or a dam count to make a prediction. These are preliminary
river mouth forecasts. Ocean fishing and several other processes
can change what anglers find. The state numbers are inputs and
cannot compete against an estimate of catch per angler.

Reuse the exact 2014–19 Washington weekly and August rates and the
Astoria tide model with its existing lead-specific fitted slopes.
Require reproduction on the earlier samples before accepting any
new score. Use heights strictly before issue. Keep August 1–21 and
all existing filters, including zero catches and at least ten anglers.
Forecast at 1–14 full local days before local midnight of the target
day. The source time for a historical water observation may differ
from the time the value became available. The calibration catch
reports can be revised. This is a replay on archived source versions,
separate from any issued Sturgeon forecast.

## One proportional rule

For each lead call the fixed tidal estimate b, in Chinook kept
per 100 anglers. Let R be the state's February or March forecast
in adult fish. Assume retained catch per unit effort scales with R.
Multiply b by R and by a single calibration factor. The factor
is 100 times all Chinook kept in the 2018–22 Washington sample,
divided by the sum of effort times b times R over those dates.
Use the same approach without R as a control for changing the
calibration years alone. Keep the original flat, weekly and tide
controls too. No tuning, clipping beyond the original nonnegative
tide rule, different stocks or post-test refit. Require all five
training years, at least 60 dates and ten per week across training.

Test 2023–26 in Washington and separately in Oregon using the
already checked interview and agency report archive only. Reuse
the existing aggregate 2026 study's original source bytes. No new
fish observations. Test estimates against fish kept per 100 reported
anglers in Washington, per 100 sampled anglers in Oregon 2024 and
per 100 estimated Oregon trips in the other years. Show each year.
Treat Oregon as a transfer test. Never pool its different units.
No 2026 Bonneville counts or other protected outcomes. Future
reported effort and catch enter scoring only. A held catch reading
and a competing issued daily catch forecast remain unavailable.

## Decision

Require at least 14 distinct eligible dates in each report, each
of the three weeks represented, complete forecasts for each lead,
and 50 Washington dates in total. Require the existing water checks
in the confirmation study to pass. In each region, compare the
candidate to all four controls at the same leads and effort.
In Washington require at least 5% lower effort-weighted RMSE in
each of days 1, 2–5, 6–10 and 11–14 pooling the four summers, and
no lead worse than a control by over 5%. Require a lower RMSE than
both the original and recalibrated tide in at least three Washington
years in days 11–14, with no annual loss against either over 10%.
In Oregon require the pooled Washington band and lead rules within
each year. A Washington pass advances only to a future blind check.
Claim no transfer unless all four Oregon reports pass. Report
unequal sampling, unweighted RMSE, absolute errors, signed bias
and linearly interpolated middle 80% of daily errors in each
lead and band. Repeated dates across leads are dependent.
No changes to the model, habitat rules or public fishing advice.
